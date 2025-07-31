
'''
import ccxt
import time
from datetime import datetime, timedelta, timezone
from django.core.management.base import BaseCommand
from django.db import connection
from performance_app.models import CoinbaseHourData


class Command(BaseCommand):
    help = 'Fetch hourly OHLCV data from Binance for BTC, ETH, SOL and store it into coinbase_hour_data'

    def handle(self, *args, **options):
        exchange = ccxt.binance({
            'enableRateLimit': True,
            'timeout': 30000,
        })

        # Force primary public endpoint
        exchange.urls['api']['public'] = 'https://fapi.binance.com/fapi/v1'

        symbols = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT']
        db_symbol_map = {'BTC/USDT': 'BTC', 'ETH/USDT': 'ETH', 'SOL/USDT': 'SOL'}
        timeframe = '1h'
        limit = 1000
        since = exchange.parse8601('2023-06-18T00:00:00Z')
        now = exchange.milliseconds()

        self.stdout.write("🧹 Truncating coinbase_hour_data table...")
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE coinbase_hour_data RESTART IDENTITY CASCADE;")

        for symbol in symbols:
            db_symbol = db_symbol_map[symbol]
            current_since = since
            self.stdout.write(f"📡 Fetching {db_symbol} data from Binance...")

            while current_since < now:
                try:
                    ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since=current_since, limit=limit)
                    if not ohlcv:
                        break

                    rows_to_insert = []
                    for candle in ohlcv:
                        ts, _, _, _, close, _ = candle

                        # ✅ Shift: close time (+1h), then align back -8h for UTC 00:00 structure
                        candle_close_time = datetime.utcfromtimestamp(ts / 1000) + timedelta(hours=1) - timedelta(hours=8)
                        candle_close_time = candle_close_time.replace(tzinfo=timezone.utc)

                        rows_to_insert.append(CoinbaseHourData(
                            symbol=db_symbol,
                            time=candle_close_time,
                            close=close
                        ))

                    CoinbaseHourData.objects.bulk_create(rows_to_insert, batch_size=500)

                    self.stdout.write(
                        f"✅ Stored {len(rows_to_insert)} rows for {db_symbol} "
                        f"up to {candle_close_time.strftime('%Y-%m-%d %H:%M:%S %Z')}"
                    )

                    current_since = ohlcv[-1][0] + 60_000  # Move to next batch
                    time.sleep(exchange.rateLimit / 1000)

                except Exception as e:
                    self.stderr.write(f"⚠️ Error fetching {symbol}: {e}")
                    time.sleep(10)

        self.stdout.write("🎉 All symbols successfully fetched and stored.")
'''
'''

import requests
import csv
from io import StringIO
from datetime import datetime, timezone
from django.core.management.base import BaseCommand
from django.db import connection
from performance_app.models import CoinbaseHourData


class Command(BaseCommand):
    help = 'Fetch OHLCV CSV from API (from 2023 to now) and store symbol, time, close into coinbase_hour_data'

    def handle(self, *args, **options):
        base_url = "http://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/future"
        symbols = ['BTC', 'ETH', 'SOL']
        start_date = "2023-01-01"
        end_date = datetime.utcnow().date().strftime("%Y-%m-%d")  # today in UTC
        resolution = "HOURLY"

        self.stdout.write("🧹 Truncating coinbase_hour_data table...")
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE coinbase_hour_data RESTART IDENTITY CASCADE;")

        for symbol in symbols:
            url = f"{base_url}/{symbol}/ohlcv"
            params = {
                "resolution": resolution,
                "start": start_date,
                "end": end_date
            }

            self.stdout.write(f"🌐 Fetching {symbol} from {start_date} to {end_date}...")
            try:
                response = requests.get(url, params=params)
                response.raise_for_status()

                csv_file = StringIO(response.text)
                reader = csv.DictReader(csv_file)

                rows_to_insert = []
                for row in reader:
                    timestamp_str = row['t']
                    close = float(row['close'])

                    # Parse timestamp and set as UTC
                    dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                    dt = dt.replace(tzinfo=timezone.utc)

                    rows_to_insert.append(CoinbaseHourData(
                        symbol=symbol,
                        time=dt,
                        close=close
                    ))

                CoinbaseHourData.objects.bulk_create(rows_to_insert, batch_size=500)
                self.stdout.write(f"✅ Inserted {len(rows_to_insert)} rows for {symbol}")

            except Exception as e:
                self.stderr.write(f"❌ Error for {symbol}: {e}")

        self.stdout.write("🎉 All data from 2023 to now successfully stored.")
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
        base_url = "http://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/future"
        symbols = ['BTC', 'ETH', 'SOL']
        resolution = "HOURLY"

        # ⏱️ Calculate dynamic date range: now and 2 years back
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
