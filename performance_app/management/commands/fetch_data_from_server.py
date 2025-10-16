from django.utils.timezone import make_aware, is_naive


import io
import requests
import pandas as pd
from decimal import Decimal
from datetime import datetime, timezone
from django.core.management.base import BaseCommand

from performance_app.models import (
    ALLStrategies, Order,
    Strategy1, Strategy2, Strategy3, Strategy4, Strategy5,
    Strategy6, Strategy7, Strategy8, Strategy9, Strategy10, Strategy11, Strategy12,
    Strategy1Backtest, Strategy2Backtest, Strategy3Backtest,
    Strategy4Backtest, Strategy5Backtest, Strategy6Backtest,
    Strategy7Backtest, Strategy8Backtest, Strategy9Backtest,
    Strategy10Backtest, Strategy11Backtest, Strategy12Backtest,
)

# === Model Mappings ===
STRATEGY_MODEL_MAP = {
    1: Strategy1, 2: Strategy2, 3: Strategy3, 4: Strategy4, 5: Strategy5,
    6: Strategy6, 7: Strategy7, 8: Strategy8, 9: Strategy9,
    10: Strategy10, 11: Strategy11, 12: Strategy12,
}

BACKTEST_MODEL_MAP = {
    1: Strategy1Backtest, 2: Strategy2Backtest, 3: Strategy3Backtest,
    4: Strategy4Backtest, 5: Strategy5Backtest, 6: Strategy6Backtest,
    7: Strategy7Backtest, 8: Strategy8Backtest, 9: Strategy9Backtest,
    10: Strategy10Backtest, 11: Strategy11Backtest, 12: Strategy12Backtest,
}

BASE_URL = "https://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/api"

class Command(BaseCommand):
    help = "Fetch ALL strategies, orders, trades, and backtests from API and store in DB"

    def handle(self, *args, **options):

        # === 1. Fetch & insert ALLStrategies ===
        try:
            self.stdout.write(" Fetching /strategies ...")
            r = requests.get(f"{BASE_URL}/strategies", timeout=15)
            r.raise_for_status()
            strategies = r.json()

            self.stdout.write(" Truncating ALLStrategies ...")
            ALLStrategies.objects.all().delete()

            ALLStrategies.objects.bulk_create([
                ALLStrategies(
                    id=s.get("id"),
                    symbol=s.get("symbol"),
                    factor=s.get("factor"),
                    resolution=s.get("resolution"),
                    strategy=s.get("strategy"),
                    trigger_minute=s.get("triggerMinute"),
                    papertrade=s.get("papertrade"),
                    disabled=s.get("disabled")
                ) for s in strategies
            ])
            self.stdout.write(self.style.SUCCESS(f" Inserted {len(strategies)} strategies into ALLStrategies"))

        except Exception as e:
            self.stderr.write(f" Error fetching /strategies: {e}")
            strategies = []

        # === 2. Fetch & insert Orders ===
        try:
            self.stdout.write(" Fetching /orders ...")
            r = requests.get(f"{BASE_URL}/orders", timeout=15)
            r.raise_for_status()
            orders = r.json()

            self.stdout.write(" Truncating Order table ...")
            Order.objects.all().delete()

                         
            for order_data in orders:
                    ts_str = order_data.get("timestamp")
                    try:
                        transacted_time = datetime.fromisoformat(ts_str) if ts_str else None
                    except ValueError:
                        transacted_time = datetime.strptime(ts_str, "%Y-%m-%dT%H:%M:%S.%f")

                    if transacted_time and transacted_time.tzinfo is None:
                        transacted_time = transacted_time.replace(tzinfo=timezone.utc)

                    amount = Decimal(str(order_data.get("amount") or 0))
                    fee = Decimal(str(order_data.get("fee") or 0))
                    transacted_price = Decimal(str(order_data.get("transactedPrice") or 0))

                    total_order_value = amount * transacted_price if amount and transacted_price else None
                    fee_ratio = (fee / total_order_value) if total_order_value and total_order_value != 0 else None

                    Order.objects.create(
                        trade_id=str(order_data.get("id")),
                        symbol=order_data.get("symbol"),
                        amount=amount,
                        fee=fee,
                        order_type=order_data.get("type"),
                        price_during_signal=Decimal(str(order_data.get("signalPrice") or 0)),
                        price_after_transacted=transacted_price,
                        transacted_time=transacted_time,
                        total_order_value=total_order_value,
                        fee_ratio=fee_ratio
                    )

            self.stdout.write(self.style.SUCCESS(f" Inserted {len(orders)} orders"))

        except Exception as e:
            self.stderr.write(f" Error fetching /orders: {e}")

        # === 3. Fetch & insert trades and backtests per strategy ===
        for s in strategies:
            strategy_id = s.get("id")
            trade_model = STRATEGY_MODEL_MAP.get(strategy_id)
            backtest_model = BACKTEST_MODEL_MAP.get(strategy_id)

            # === 3A: Trades ===
            if trade_model:
                try:
                    self.stdout.write(f" Fetching /strategies/{strategy_id}/trades ...")
                    r = requests.get(f"{BASE_URL}/strategies/{strategy_id}/trades", timeout=15)
                    r.raise_for_status()
                    trades = r.json()

                    self.stdout.write(f" Truncating Strategy{strategy_id} table ...")
                    trade_model.objects.all().delete()

                    trade_model.objects.bulk_create([
                        trade_model(
                            amount=Decimal(t.get("amount")) if t.get("amount") else None,
                            closed_at=datetime.fromisoformat(t.get("closedAt")) if t.get("closedAt") else None,
                            entry_price=Decimal(t.get("entryPrice")) if t.get("entryPrice") else None,
                            exit_price=Decimal(t.get("exitPrice")) if t.get("exitPrice") else None,
                            opened_at=datetime.fromisoformat(t.get("openedAt")) if t.get("openedAt") else None,
                            pnl=Decimal(t.get("pnl")) if t.get("pnl") else None,
                        ) for t in trades
                    ])
                    self.stdout.write(self.style.SUCCESS(f" Inserted {len(trades)} trades for strategy {strategy_id}"))

                except Exception as e:
                    self.stderr.write(f" Error fetching trades for strategy {strategy_id}: {e}")
            else:
                self.stderr.write(f" No trade model for strategy {strategy_id}")

            # === 3B: Backtests (CSV) ===
            if backtest_model:
                try:
                    self.stdout.write(f" Fetching /strategies/{strategy_id}/backtest (CSV)...")
                    r = requests.post(f"{BASE_URL}/strategies/{strategy_id}/backtest", headers={"accept": "application/json"}, timeout=120)

                    r.raise_for_status()

                    if not r.content:
                        self.stderr.write(f" Empty backtest CSV for strategy {strategy_id}")
                        continue

                    df = pd.read_csv(io.StringIO(r.content.decode("utf-8")))

                    required_cols = {'t', 'close', 'backtest_signal', 'signal', 'signal_price', 'amount'}
                    if not required_cols.issubset(df.columns):
                        self.stderr.write(f" CSV missing required columns: {df.columns}")
                        continue

                    self.stdout.write(f" Truncating strategy_{strategy_id}_backtest ...")
                    backtest_model.objects.all().delete()

                    rows = []
                    for _, row in df.iterrows():
                        dt = pd.to_datetime(row['t'])
                        if is_naive(dt):
                            dt = make_aware(dt)

                        rows.append(
                            backtest_model(
                                time=dt,
                                close=row['close'],
                                backtest_signal=row['backtest_signal'],
                                signal=row['signal'],
                                signal_price=row['signal_price'],
                                amount=row['amount'],
                            )
                        )

                    backtest_model.objects.bulk_create(rows)
                    self.stdout.write(self.style.SUCCESS(f" Inserted {len(rows)} backtest rows for strategy {strategy_id}"))

                except Exception as e:
                    self.stderr.write(f" Error fetching backtest for strategy {strategy_id}: {e}")
            else:
                self.stderr.write(f" No backtest model for strategy {strategy_id}")



