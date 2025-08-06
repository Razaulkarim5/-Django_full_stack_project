



from django.core.management.base import BaseCommand
from decimal import Decimal
import pandas as pd
from performance_app.models import (
    CoinbaseHourData,
    Strategy1, Strategy2, Strategy3, Strategy4, Strategy5,
    Strategy6, Strategy7, Strategy8, Strategy9, Strategy10, Strategy11, Strategy12,
    Strategy1Equity, Strategy2Equity, Strategy3Equity, Strategy4Equity, Strategy5Equity,
    Strategy6Equity, Strategy7Equity, Strategy8Equity, Strategy9Equity, Strategy10Equity, Strategy11Equity, Strategy12Equity
)

class Command(BaseCommand):
    help = "Fully rebuild and fill all StrategyEquity tables with benchmark, custom price, and strategy equity."

    def handle(self, *args, **kwargs):
        strategy_map = {
            1: (Strategy1, Strategy1Equity, 'BTC'),
            2: (Strategy2, Strategy2Equity, 'BTC'),
            3: (Strategy3, Strategy3Equity, 'BTC'),
            4: (Strategy4, Strategy4Equity, 'BTC'),
            5: (Strategy5, Strategy5Equity, 'BTC'),
            6: (Strategy6, Strategy6Equity, 'BTC'),
            7: (Strategy7, Strategy7Equity, 'BTC'),
            8: (Strategy8, Strategy8Equity, 'BTC'),
            9: (Strategy9, Strategy9Equity, 'BTC'),
            10: (Strategy10, Strategy10Equity, 'ETH'),
            11: (Strategy11, Strategy11Equity, 'BTC'),
            12: (Strategy12, Strategy12Equity, 'BTC'),
        }

        btc_prices = pd.Series({r.time: r.close for r in CoinbaseHourData.objects.filter(symbol='BTC')})
        eth_prices = pd.Series({r.time: r.close for r in CoinbaseHourData.objects.filter(symbol='ETH')})

        # Clear old equity data
        for _, equity_model, _ in strategy_map.values():
            equity_model.objects.all().delete()

        for sid, (strategy_model, equity_model, symbol) in strategy_map.items():
            self.stdout.write(f" Processing Strategy {sid} ({symbol})")

            trades = list(strategy_model.objects.all().values('opened_at', 'closed_at', 'entry_price', 'exit_price', 'amount'))
            if not trades:
                self.stdout.write(self.style.WARNING(f" No trades for Strategy {sid}. Skipping."))
                continue

            signal_rows = []
            strategy_price_map = {}

            for t in trades:
                if t['closed_at'] is None or t['opened_at'] is None:
                    self.stdout.write(self.style.WARNING(f" Skipping trade with missing dates: {t}"))
                    continue

                amt = float(t['amount'])
                open_time = pd.to_datetime(t['opened_at']).floor('h')
                close_time = pd.to_datetime(t['closed_at']).floor('h')

                signal_rows.append({'time': open_time, 'signal': 1 if amt > 0 else -1})
                signal_rows.append({'time': close_time, 'signal': 0})

                strategy_price_map[(symbol, open_time)] = float(t['entry_price'])
                strategy_price_map[(symbol, close_time)] = float(t['exit_price'])

            if not signal_rows:
                self.stdout.write(self.style.WARNING(f"⚠️ No valid trades for Strategy {sid}. Skipping."))
                continue

            df = pd.DataFrame(signal_rows).drop_duplicates('time')
            df['time'] = pd.to_datetime(df['time'])
            df = df.set_index('time').sort_index()

            full_range = pd.date_range(start=df.index.min(), end=df.index.max(), freq='1h')
            df = df.reindex(full_range).ffill().reset_index().rename(columns={'index': 'time'})
            df['signal_t_1'] = df['signal'].shift(1).fillna(0)
            df['symbol'] = symbol

            # Benchmark prices
            df['benchmark_price_Eth'] = df['time'].map(eth_prices).ffill().bfill()
            df['benchmark_price_BTC'] = df['time'].map(btc_prices).ffill().bfill()

            # Benchmark equity
            df['pct_change_btc'] = df['benchmark_price_BTC'].pct_change().fillna(0)
            df['pct_change_eth'] = df['benchmark_price_Eth'].pct_change().fillna(0)
            df['equity_i_btc'] = df['pct_change_btc'].cumsum()
            df['equity_i_eth'] = df['pct_change_eth'].cumsum()

            # Strategy equity
            df['pnl'] = df['signal_t_1'] * (df['pct_change_eth'] if symbol == 'ETH' else df['pct_change_btc'])
            df['equity_strategy'] = df['pnl'].cumsum()

            # Strategy price (custom)
            df['price_strategies'] = df.apply(lambda row: strategy_price_map.get((row['symbol'], row['time'])), axis=1)
            df['customized_price_iii'] = df['price_strategies']

            if symbol == 'ETH':
                df['customized_price_iii'] = df['customized_price_iii'].fillna(df['benchmark_price_Eth'])
            else:
                df['customized_price_iii'] = df['customized_price_iii'].fillna(df['benchmark_price_BTC'])

            df['pct_change_iii'] = df['customized_price_iii'].pct_change().fillna(0)
            df['pnl_iii'] = df['pct_change_iii'] * df['signal_t_1']
            df['equity_iii'] = df['pnl_iii'].cumsum()

            # Save to DB
            records = []
            for _, row in df.iterrows():
                records.append(equity_model(
                    time=row['time'], symbol=row['symbol'],
                    signal=int(row['signal']), signal_t_1=int(row['signal_t_1']),
                    pct_change_btc=row['pct_change_btc'], pct_change_eth=row['pct_change_eth'],
                    benchmark_price_BTC=row['benchmark_price_BTC'], benchmark_price_Eth=row['benchmark_price_Eth'],
                    equity_i_btc=row['equity_i_btc'], equity_i_eth=row['equity_i_eth'],
                    pnl=row['pnl'], equity_strategy=row['equity_strategy'],
                    price_strategies=row['price_strategies'], customized_price_iii=row['customized_price_iii'],
                    pct_change_iii=row['pct_change_iii'],
                    pnl_iii=Decimal(str(row['pnl_iii'])).quantize(Decimal("0.00000001")),
                    equity_iii=row['equity_iii']
                ))

            equity_model.objects.bulk_create(records, batch_size=500)
            self.stdout.write(self.style.SUCCESS(f" Strategy {sid} saved {len(records)} rows."))

        self.stdout.write(self.style.SUCCESS(" All strategies processed with benchmark + strategy + custom equity."))
