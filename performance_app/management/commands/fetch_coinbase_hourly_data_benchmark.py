'''

import requests
import csv
from io import StringIO
from datetime import datetime, timezone, timedelta
from django.core.management.base import BaseCommand
from django.db import connection
from performance_app.models import CoinbaseHourData


class Command(BaseCommand):
    help = 'Fetch OHLCV CSV from API for the latest 2 years and store symbol, time, close into coinbase_hour_data'

    def handle(self, *args, **options):
        base_url = "https://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/api/future"
        symbols = ['BTC', 'ETH', 'SOL']
        resolution = "HOURLY"

        #  Calculate dynamic date range: now and 2 years back
        end_date = datetime.utcnow().date()
        start_date = (datetime.utcnow() - timedelta(days=730)).date()

        # Format as strings for API
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        self.stdout.write(" Truncating coinbase_hour_data table...")
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE coinbase_hour_data RESTART IDENTITY CASCADE;")

        for symbol in symbols:
            url = f"{base_url}/{symbol}/ohlcv"
            params = {
                "resolution": resolution,
                "start": start_str,
                "end": end_str
            }

            self.stdout.write(f" Fetching {symbol} from {start_str} to {end_str}...")
            try:
                response = requests.get(url, params=params)
                response.raise_for_status()

                csv_file = StringIO(response.text)
                reader = csv.DictReader(csv_file)

                rows_to_insert = []
                for row in reader:
                    timestamp_str = row['t']
                    close = float(row['close'])

                    # Parse timestamp as UTC
                    dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                    dt = dt.replace(tzinfo=timezone.utc)

                    rows_to_insert.append(CoinbaseHourData(
                        symbol=symbol,
                        time=dt,
                        close=close
                    ))

                CoinbaseHourData.objects.bulk_create(rows_to_insert, batch_size=500)
                self.stdout.write(f" Inserted {len(rows_to_insert)} rows for {symbol}")

            except Exception as e:
                self.stderr.write(f" Error fetching {symbol}: {e}")

        self.stdout.write(" Latest 2 years of data successfully stored.")'''



import requests
import csv
from io import StringIO
from datetime import datetime, timezone, timedelta
from django.core.management.base import BaseCommand
from django.db import connection
from performance_app.models import CoinbaseHourData


class Command(BaseCommand):
    help = 'Fetch OHLCV CSV from API for the latest 2 years and store symbol, time, close into coinbase_hour_data'

    def handle(self, *args, **options):
        base_url = "https://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/api/future"
        symbols = ['BTC', 'ETH', 'SOL']
        resolution = "HOURLY"

        #  Calculate dynamic date range: now and 2 years back
        end_date = datetime.utcnow().date()
        start_date = (datetime.utcnow() - timedelta(days=730)).date()

        # Format as strings for API
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        self.stdout.write(" Truncating coinbase_hour_data table...")
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE coinbase_hour_data RESTART IDENTITY CASCADE;")

        for symbol in symbols:
            url = f"{base_url}/{symbol}/ohlcv"
            params = {
                "resolution": resolution,
                "start": start_str,
                "end": end_str
            }

            self.stdout.write(f" Fetching {symbol} from {start_str} to {end_str}...")
            try:
                response = requests.get(url, params=params)
                response.raise_for_status()

                csv_file = StringIO(response.text)
                reader = csv.DictReader(csv_file)

                rows_to_insert = []
                for row in reader:
                    timestamp_str = row['t']
                    close = float(row['close'])

                    # Parse timestamp as UTC
                    dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                    dt = dt.replace(tzinfo=timezone.utc)

                    rows_to_insert.append(CoinbaseHourData(
                        symbol=symbol,
                        time=dt,
                        close=close
                    ))

                CoinbaseHourData.objects.bulk_create(rows_to_insert, batch_size=500)
                self.stdout.write(f" Inserted {len(rows_to_insert)} rows for {symbol}")

            except Exception as e:
                self.stderr.write(f" Error fetching {symbol}: {e}")

        self.stdout.write(" Latest 2 years of data successfully stored.")
