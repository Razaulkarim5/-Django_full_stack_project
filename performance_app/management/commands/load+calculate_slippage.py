

import pandas as pd
from django.core.management.base import BaseCommand
from django.db.models import Q
from performance_app.models import (
    Order, SlippageReport,
    Strategy1, Strategy2, Strategy3, Strategy4,
    Strategy5, Strategy6, Strategy7, Strategy8,
    Strategy9, Strategy10, Strategy11, Strategy12
)

class Command(BaseCommand):
    help = "Calculate and store slippage data for all BTC/ETH strategies"

    def handle(self, *args, **kwargs):
        self.stdout.write(" Truncating existing slippage data...")
        SlippageReport.objects.all().delete()

        self.stdout.write(" Loading BTC and ETH orders...")
        btc_orders = pd.DataFrame(list(Order.objects.filter(Q(symbol__startswith='BTC') | Q(symbol__startswith='ZBTC')).values()))
        eth_orders = pd.DataFrame(list(Order.objects.filter(Q(symbol__startswith='ETH') | Q(symbol__startswith='ZETH')).values()))

        if btc_orders.empty and eth_orders.empty:
            self.stdout.write(self.style.WARNING(" No BTC or ETH orders found."))
            return

        if not btc_orders.empty:
            btc_orders['transacted_time'] = pd.to_datetime(btc_orders['transacted_time'], utc=True)

        if not eth_orders.empty:
            eth_orders['transacted_time'] = pd.to_datetime(eth_orders['transacted_time'], utc=True)

        strategy_models = {
            1: (Strategy1, 'BTC'), 2: (Strategy2, 'BTC'), 3: (Strategy3, 'BTC'),
            4: (Strategy4, 'BTC'), 5: (Strategy5, 'BTC'), 6: (Strategy6, 'BTC'),
            7: (Strategy7, 'BTC'), 8: (Strategy8, 'BTC'), 9: (Strategy9, 'BTC'),
            10: (Strategy10, 'ETH'), 11: (Strategy11, 'BTC'),12:(Strategy12, 'BTC')
        }

        for num, (model, asset) in strategy_models.items():
            self.stdout.write(f" Loading strategy_{num} ({asset})...")
            strategy_df = pd.DataFrame(list(model.objects.all().values()))
            if strategy_df.empty:
                self.stdout.write(self.style.WARNING(f" strategy_{num} has no data. Skipping."))
                continue

            strategy_df['openedAt'] = pd.to_datetime(strategy_df['opened_at'], utc=True)
            strategy_df['closedAt'] = pd.to_datetime(strategy_df['closed_at'], utc=True)

            for required_col in ['entry_price', 'exit_price']:
                if required_col not in strategy_df.columns:
                    raise KeyError(f" Missing column '{required_col}' in strategy_{num} model.")

            orders = btc_orders.copy() if asset == 'BTC' else eth_orders.copy()

            self.stdout.write(f" Matching orders for strategy_{num}...")
            matched_df = self.process_slippage(orders, strategy_df, asset)
            self.stdout.write(f" Matches found: {len(matched_df)}")

            if not matched_df.empty:
                self.stdout.write(f" Saving strategy_{num} slippage...")
                self.save_to_db(matched_df)

        self.stdout.write(self.style.SUCCESS(" All BTC and ETH strategies processed."))

    def process_slippage(self, order_df, strategy_df, symbol):
        order_df['signal_time'] = pd.NaT
        order_df['signal_price'] = None

        for i, row in order_df.iterrows():
            t = row['transacted_time']

            open_match = strategy_df[
                (abs((strategy_df['openedAt'] - t).dt.total_seconds()) <= 60)
            ]
            if not open_match.empty:
                order_df.at[i, 'signal_time'] = open_match.iloc[0]['openedAt']
                order_df.at[i, 'signal_price'] = open_match.iloc[0]['entry_price']
                continue

            close_match = strategy_df[
                (abs((strategy_df['closedAt'] - t).dt.total_seconds()) <= 60)
            ]
            if not close_match.empty:
                order_df.at[i, 'signal_time'] = close_match.iloc[0]['closedAt']
                order_df.at[i, 'signal_price'] = close_match.iloc[0]['exit_price']

        order_df = order_df.dropna(subset=['signal_time', 'signal_price'])

        order_df['slippage'] = (order_df['signal_price'] - order_df['price_after_transacted']) * order_df['amount']
        order_df['slippage_percentage'] = (
            order_df['slippage'].abs() / order_df['signal_price'].replace(0, pd.NA)
        ) * 100
        order_df['direction'] = order_df['amount'].apply(lambda x: 'SELL' if x < 0 else 'BUY')
        order_df['symbol'] = symbol.upper()

        return order_df[[
            'signal_time', 'transacted_time', 'price_after_transacted',
            'signal_price', 'order_type', 'fee', 'symbol', 'amount',
            'slippage', 'direction', 'slippage_percentage'
        ]].rename(columns={'signal_price': 'price_during_signal'})

    def save_to_db(self, df):
        objs = [
            SlippageReport(
                signal_time=row['signal_time'],
                transacted_time=row['transacted_time'],
                price_during_signal=row['price_during_signal'],
                price_after_transacted=row['price_after_transacted'],
                order_type=row['order_type'],
                fee=row['fee'],
                symbol=row['symbol'],
                amount=row['amount'],
                slippage=row['slippage'],
                direction=row['direction'],
                slippage_percentage=row['slippage_percentage'],
            )
            for _, row in df.iterrows()
        ]
        SlippageReport.objects.bulk_create(objs)
