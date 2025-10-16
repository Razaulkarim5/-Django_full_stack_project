
from django.utils.timezone import make_aware, is_naive
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from django.db import connection
from performance_app import models
import requests
import csv
import io

CURRENT_URL_TEMPLATE = "https://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/api/strategies/{}/data/snapshot"
PREVIOUS_URL_TEMPLATE = "https://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/api/strategies/{}/data/snapshot/previous"

# Define how each strategy maps CSV columns to model fields
STRATEGY_FIELD_MAP = {
    1: {"supply_active_1y_2y": "SUPPLY_ACTIVE_1Y_2Y"},
    2: {"derivatives_futures_open_interest_perpetual_sum": "DERIVATIVES_FUTURES_OPEN_INTEREST_PERPETUAL_SUM"},
    3: {"breakdowns_realized_cap_by_age_1y_2y": "BREAKDOWNS_REALIZED_CAP_BY_AGE_1Y_2Y"},
    4: {"addresses_supply_distribution_relative_1k_10k": "ADDRESSES_SUPPLY_DISTRIBUTION_RELATIVE_1K_10K"},
    5: {"supply_hodl_waves_1y_2y": "SUPPLY_HODL_WAVES_1Y_2Y"},
    6: {"market_realized_volatility_3month": "MARKET_REALIZED_VOLATILITY_3MONTH"},
    7: {"derivatives_options_atm_implied_volatility_1month": "DERIVATIVES_OPTIONS_ATM_IMPLIED_VOLATILITY_1MONTH"},
    8: {"derivatives_futures_estimated_leverage_ratio": "DERIVATIVES_FUTURES_ESTIMATED_LEVERAGE_RATIO"},
    9: {
        "close_x": "close_x",
        "close_y": "close_y",
        "price_coinbase_premium_ccxt": "PRICE_COINBASE_PREMIUM_CCXT"
    },
    10: {
        "close_x": "close_x",
        "close_y": "close_y",
        "price_coinbase_premium_ccxt": "PRICE_COINBASE_PREMIUM_CCXT"
    },
    11: {
        "distribution_balances_over_spot_volume_daily": "DISTRIBUTION_BALANCES_OVER_SPOT_VOLUME_DAILY"
    },
    12: {
        "oi": "oi",
        "bal_usdt": "bal_usdt",
        "bal_usdc": "bal_usdc",
        "fut_oi_stablecoin_bal": "FUTURE_OPEN_INTEREST_PERPETUAL_SUM_NATIVE_DIV_STABLECOIN_EXCHANGES_BALANCE"
    },
}

# Map to your Django models
CURRENT_MODEL_MAP = {
    1: models.FactorStrategy1SnapshotCurrentWeek,
    2: models.FactorStrategy2SnapshotCurrentWeek,
    3: models.FactorStrategy3SnapshotCurrentWeek,
    4: models.FactorStrategy4SnapshotCurrentWeek,
    5: models.FactorStrategy5SnapshotCurrentWeek,
    6: models.FactorStrategy6SnapshotCurrentWeek,
    7: models.FactorStrategy7SnapshotCurrentWeek,
    8: models.FactorStrategy8SnapshotCurrentWeek,
    9: models.FactorStrategy9SnapshotCurrentWeek,
    10: models.FactorStrategy10SnapshotCurrentWeek,
    11: models.FactorStrategy11SnapshotCurrentWeek,
    12: models.FactorStrategy12SnapshotCurrentWeek,
}

PREVIOUS_MODEL_MAP = {
    1: models.FactorStrategy1SnapshotPrevWeek,
    2: models.FactorStrategy2SnapshotPrevWeek,
    3: models.FactorStrategy3SnapshotPrevWeek,
    4: models.FactorStrategy4SnapshotPrevWeek,
    5: models.FactorStrategy5SnapshotPrevWeek,
    6: models.FactorStrategy6SnapshotPrevWeek,
    7: models.FactorStrategy7SnapshotPrevWeek,
    8: models.FactorStrategy8SnapshotPrevWeek,
    9: models.FactorStrategy9SnapshotPrevWeek,
    10: models.FactorStrategy10SnapshotPrevWeek,
    11: models.FactorStrategy11SnapshotPrevWeek,
    12: models.FactorStrategy12SnapshotPrevWeek,
}

def truncate_table(table_name):
    with connection.cursor() as cursor:
        cursor.execute(f'TRUNCATE TABLE "{table_name}" RESTART IDENTITY CASCADE')

class Command(BaseCommand):
    help = 'Load current and previous week strategy data from remote CSVs'

    def fetch_and_store(self, strategy_id, url_template, model, label):
        url = url_template.format(strategy_id)
        self.stdout.write(f"Fetching {label} snapshot for Strategy {strategy_id} from {url}")

        try:
            response = requests.get(url)
            response.raise_for_status()
            content = response.text.strip()
            if not content:
                self.stderr.write(f"Empty response from {label.lower()} strategy {strategy_id}")
                return
        except Exception as e:
            self.stderr.write(f"Failed to fetch {label.lower()} strategy {strategy_id}: {e}")
            return

        table_name = model._meta.db_table
        truncate_table(table_name)
        self.stdout.write(f"Truncated {table_name} and reset primary key ID")

        reader = csv.DictReader(io.StringIO(content))
        mapping = STRATEGY_FIELD_MAP.get(strategy_id, {})
        objects = []

        for row in reader:
            try:
                dt = parse_datetime(row['t']) if 't' in row else None
                if dt and is_naive(dt):
                    dt = make_aware(dt)

                kwargs = {
                    't': dt
                }
                for field_name, csv_col_name in mapping.items():
                    value = row.get(csv_col_name)
                    if value not in (None, '', 'null'):
                        try:
                            kwargs[field_name] = float(value)
                        except ValueError:
                            kwargs[field_name] = None
                    else:
                        kwargs[field_name] = None

                objects.append(model(**kwargs))
            except Exception as e:
                self.stderr.write(f"Skipping row due to error: {e}")

        if objects:
            model.objects.bulk_create(objects, batch_size=500)
            self.stdout.write(f"Inserted {len(objects)} rows into {table_name}")
        else:
            self.stdout.write(f"No valid data to insert for strategy {strategy_id}")

    def handle(self, *args, **kwargs):
        for strategy_id in range(1, 13):
            self.fetch_and_store(strategy_id, CURRENT_URL_TEMPLATE, CURRENT_MODEL_MAP[strategy_id], label="Current")
            self.fetch_and_store(strategy_id, PREVIOUS_URL_TEMPLATE, PREVIOUS_MODEL_MAP[strategy_id], label="Previous")
