from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from django.db import connection
from performance_app import models  # Replace with your actual app name
import requests
import csv
import io

STRATEGY_MODEL_MAP = {
    1: models.FactorStrategy1Snapshot,
    2: models.FactorStrategy2Snapshot,
    3: models.FactorStrategy3Snapshot,
    4: models.FactorStrategy4Snapshot,
    5: models.FactorStrategy5Snapshot,
    6: models.FactorStrategy6Snapshot,
    7: models.FactorStrategy7Snapshot,
    8: models.FactorStrategy8Snapshot,
    9: models.FactorStrategy9Snapshot,
    10: models.FactorStrategy10Snapshot,
    11: models.FactorStrategy11Snapshot,
    12: models.FactorStrategy12Snapshot,
}

BASE_URL_TEMPLATE = "http://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/strategies/{}/data/snapshot"

def truncate_table(table_name):
    with connection.cursor() as cursor:
        cursor.execute(f'TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE')

class Command(BaseCommand):
    help = 'Fetch, truncate (including resetting ID), and store factor strategy snapshot data into each table'

    def handle(self, *args, **kwargs):
        for strategy_id in range(1, 13):
            url = BASE_URL_TEMPLATE.format(strategy_id)
            self.stdout.write(f"📡 Fetching CSV data for Strategy {strategy_id} from {url}...")

            try:
                response = requests.get(url)
                response.raise_for_status()
                content = response.text.strip()
                if not content:
                    self.stderr.write(f"❌ Empty response from strategy {strategy_id}")
                    continue
            except Exception as e:
                self.stderr.write(f"❌ Failed to fetch strategy {strategy_id}: {e}")
                continue

            model = STRATEGY_MODEL_MAP[strategy_id]
            table_name = model._meta.db_table

            # ✅ Truncate + Reset ID
            truncate_table(table_name)
            self.stdout.write(f"🗑️ Truncated {table_name} and reset primary key ID")

            reader = csv.DictReader(io.StringIO(content))
            objects = []

            for row in reader:
                try:
                    obj = model(
                        t=parse_datetime(row.get("t")),
                        close_x=float(row.get("close_x", 0)) if "close_x" in row else None,
                        close_y=float(row.get("close_y", 0)) if "close_y" in row else None,
                        price_coinbase_premium_ccxt=float(row.get("PRICE_COINBASE_PREMIUM_CCXT", 0)) if "PRICE_COINBASE_PREMIUM_CCXT" in row else None,
                    )
                    objects.append(obj)
                except Exception as e:
                    self.stderr.write(f"⚠️ Skipping row due to error: {e}")

            if objects:
                model.objects.bulk_create(objects, batch_size=500)
                self.stdout.write(f"✅ Inserted {len(objects)} rows into {table_name}")
            else:
                self.stdout.write(f"⚠️ No valid data to insert for strategy {strategy_id}")

'''


#LATEST2 WEEKS
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from django.db import connection
from performance_app import models  # ✅ Replace with your actual app name
import requests
import csv
import io
from datetime import datetime, timedelta

STRATEGY_MODEL_MAP = {
    1: models.FactorStrategy1Snapshot,
    2: models.FactorStrategy2Snapshot,
    3: models.FactorStrategy3Snapshot,
    4: models.FactorStrategy4Snapshot,
    5: models.FactorStrategy5Snapshot,
    6: models.FactorStrategy6Snapshot,
    7: models.FactorStrategy7Snapshot,
    8: models.FactorStrategy8Snapshot,
    9: models.FactorStrategy9Snapshot,
    10: models.FactorStrategy10Snapshot,
    11: models.FactorStrategy11Snapshot,
    12: models.FactorStrategy12Snapshot,
}

BASE_URL_TEMPLATE = "http://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/strategies/{}/data/snapshot"

class Command(BaseCommand):
    help = 'Fetch and update only the latest 2 weeks of data for all factor strategy snapshot tables'

    def handle(self, *args, **kwargs):
        two_weeks_ago = datetime.utcnow() - timedelta(weeks=2)

        for strategy_id in range(1, 13):
            url = BASE_URL_TEMPLATE.format(strategy_id)
            self.stdout.write(f"📡 Fetching CSV data for Strategy {strategy_id} from {url}...")

            try:
                response = requests.get(url)
                response.raise_for_status()
                content = response.text.strip()
                if not content:
                    self.stderr.write(f"❌ Empty response from strategy {strategy_id}")
                    continue
            except Exception as e:
                self.stderr.write(f"❌ Failed to fetch strategy {strategy_id}: {e}")
                continue

            model = STRATEGY_MODEL_MAP[strategy_id]
            table_name = model._meta.db_table

            # ✅ Step 1: Delete only last 2 weeks of data
            deleted_count, _ = model.objects.filter(t__gte=two_weeks_ago).delete()
            self.stdout.write(f"🧹 Deleted {deleted_count} rows from the last 2 weeks in {table_name}")

            # ✅ Step 2: Filter and insert only latest 2 weeks
            reader = csv.DictReader(io.StringIO(content))
            objects = []

            for row in reader:
                try:
                    row_time = parse_datetime(row.get("t"))
                    if row_time and row_time >= two_weeks_ago:
                        obj = model(
                            t=row_time,
                            close_x=float(row.get("close_x", 0)) if "close_x" in row else None,
                            close_y=float(row.get("close_y", 0)) if "close_y" in row else None,
                            price_coinbase_premium_ccxt=float(row.get("PRICE_COINBASE_PREMIUM_CCXT", 0)) if "PRICE_COINBASE_PREMIUM_CCXT" in row else None,
                        )
                        objects.append(obj)
                except Exception as e:
                    self.stderr.write(f"⚠️ Skipping row due to error: {e}")

            if objects:
                model.objects.bulk_create(objects, batch_size=500)
                self.stdout.write(f"✅ Inserted {len(objects)} rows into {table_name}")
            else:
                self.stdout.write(f"⚠️ No new data to insert into {table_name}")
'''