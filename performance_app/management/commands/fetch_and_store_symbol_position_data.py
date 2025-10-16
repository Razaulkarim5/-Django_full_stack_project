from django.core.management.base import BaseCommand
from performance_app.models import SymbolPosition
import requests
from datetime import datetime


class Command(BaseCommand):
    help = 'Fetch symbol position data and store it in the SymbolPosition table'

    def handle(self, *args, **kwargs):
        url = 'https://ec2-54-65-253-74.ap-northeast-1.compute.amazonaws.com/api/positions'

        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            if not isinstance(data, list):
                self.stdout.write(self.style.ERROR("Unexpected API response format. Expected a list."))
                return

            # Optional: Clear old entries first
            SymbolPosition.objects.all().delete()

            to_create = []
            for item in data:
                to_create.append(SymbolPosition(
                    symbol=item.get('symbol'),
                    recorded_amount=item.get('recorded_amount', 0),
                    actual_amount=item.get('actual_amount', 0),
                    amount_diff=item.get('amount_diff', 0),
                    timestamp=datetime.fromisoformat(item['timestamp'].replace("Z", "+00:00")) if 'timestamp' in item else None,
                ))

            SymbolPosition.objects.bulk_create(to_create)
            self.stdout.write(self.style.SUCCESS(f" Fetched and inserted {len(to_create)} positions."))

        except requests.RequestException as e:
            self.stdout.write(self.style.ERROR(f" Request failed: {e}"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f" Error while saving data: {e}"))
