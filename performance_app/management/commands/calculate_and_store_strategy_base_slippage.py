
import pandas as pd
from django.db import connection
from decimal import Decimal
from django.core.management.base import BaseCommand
from performance_app.models import (
    SlippageReport_strategybase,
    CoinbaseHourData,
    Strategy1, Strategy2, Strategy3, Strategy4,
    Strategy5, Strategy6, Strategy7, Strategy8,
    Strategy9, Strategy10, Strategy11, Strategy12,
)

class Command(BaseCommand):
    help = "Calculate slippage based on strategy signal time and Coinbase hourly close"

    def handle(self, *args, **kwargs):
        self.stdout.write("Clearing old slippage records using TRUNCATE...")
        with connection.cursor() as cursor:
            cursor.execute('TRUNCATE TABLE "performance_app_slippagereport_strategybase" RESTART IDENTITY CASCADE')

        self.stdout.write(" Loading Coinbase hourly data...")
        qs = CoinbaseHourData.objects.all().values()  # get all fields; we'll detect the time column
        cb_df = pd.DataFrame(list(qs))

        if cb_df.empty:
            self.stdout.write(self.style.WARNING("No CoinbaseHourData found. Exiting early."))
            return

        # detect/normalize time column
        possible_time_cols = ['time', 'ts', 'timestamp', 'datetime', 'date_time']
        time_col = next((c for c in possible_time_cols if c in cb_df.columns), None)
        if time_col is None:
            raise RuntimeError(f"Cannot find a time column in CoinbaseHourData. Columns: {list(cb_df.columns)}")

        cb_df.rename(columns={time_col: 'time'}, inplace=True)
        cb_df['time'] = pd.to_datetime(cb_df['time'], utc=True).dt.floor('H')

        # fast lookup index
        cb_lookup = cb_df.set_index(['symbol', 'time'])['close']


        strategy_map = {
            1: (Strategy1, 'BTC'), 2: (Strategy2, 'BTC'), 3: (Strategy3, 'BTC'),
            4: (Strategy4, 'BTC'), 5: (Strategy5, 'BTC'), 6: (Strategy6, 'BTC'),
            7: (Strategy7, 'BTC'), 8: (Strategy8, 'BTC'), 9: (Strategy9, 'BTC'),
            10: (Strategy10, 'ETH'), 11: (Strategy11, 'BTC'), 12: (Strategy12, 'BTC'),
        }

        def to_decimal(x):
            return Decimal(str(x)) if x is not None else Decimal(0)

        all_rows = []

        for sid, (model, symbol) in strategy_map.items():
            self.stdout.write(f" Processing Strategy {sid} ({symbol})...")
            df = pd.DataFrame(list(model.objects.all().values()))
            if df.empty:
                continue

            df['opened_at'] = pd.to_datetime(df['opened_at'], utc=True)
            df['closed_at'] = pd.to_datetime(df['closed_at'], utc=True)


            for _, row in df.iterrows():
                raw_amount = abs(to_decimal(row['amount']))  # always use +ve base

                # === ENTRY LEG ===
                entry_time = row['opened_at'].floor('H')
                entry_price = to_decimal(row['entry_price'])
                side_entry = 'BUY' if row['amount'] > 0 else 'SELL'
                signed_amount_entry = raw_amount if side_entry == 'BUY' else -raw_amount

                cb_entry = cb_df[(cb_df['symbol'] == symbol) & (cb_df['time'] == entry_time)]
                if not cb_entry.empty:
                    backtest_price = to_decimal(cb_entry.iloc[0]['close'])
                    slippage = (backtest_price - entry_price) * signed_amount_entry
                    slippage_pct = abs(slippage / entry_price) * Decimal(100) if entry_price else Decimal(0)

                    all_rows.append(SlippageReport_strategybase(
                        strategy_id=sid,
                        symbol=symbol,
                        signal_time=row['opened_at'],
                        backtest_time=entry_time,
                        signal_price=entry_price,
                        backtest_price=backtest_price,
                        order_type='entry',
                        amount=signed_amount_entry,
                        side=side_entry,
                        slippage=slippage,
                        slippage_pct=slippage_pct,
                    ))

                # === EXIT LEG ===
                exit_time = row['closed_at'].floor('H')
                exit_price = to_decimal(row['exit_price'])
                side_exit = 'SELL' if row['amount'] > 0 else 'BUY'
                signed_amount_exit = -raw_amount if side_exit == 'SELL' else raw_amount

                cb_exit = cb_df[(cb_df['symbol'] == symbol) & (cb_df['time'] == exit_time)]
                if not cb_exit.empty:
                    backtest_price = to_decimal(cb_exit.iloc[0]['close'])
                    slippage = (backtest_price - exit_price) * signed_amount_exit
                    slippage_pct = abs(slippage / exit_price) * Decimal(100) if exit_price else Decimal(0)

                    all_rows.append(SlippageReport_strategybase(
                        strategy_id=sid,
                        symbol=symbol,
                        signal_time=row['closed_at'],
                        backtest_time=exit_time,
                        signal_price=exit_price,
                        backtest_price=backtest_price,
                        order_type='exit',
                        amount=signed_amount_exit,
                        side=side_exit,
                        slippage=slippage,
                        slippage_pct=slippage_pct,
                    ))

        if all_rows:
            SlippageReport_strategybase.objects.bulk_create(all_rows)
            self.stdout.write(self.style.SUCCESS(f"Inserted {len(all_rows)} slippage records."))
        else:
            self.stdout.write(self.style.WARNING("No slippage records created."))
