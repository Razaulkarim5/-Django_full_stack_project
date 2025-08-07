from django.utils.timezone import make_aware


from django.core.management.base import BaseCommand
from django.utils.timezone import now
from django.db import connection
from performance_app import models

class Command(BaseCommand):
    help = "Compare strategy-wise data between current and previous snapshot models and store match percentage."

    def truncate_match_table(self):
        with connection.cursor() as cursor:
            cursor.execute('TRUNCATE TABLE "performance_app_strategyweeklymatch" RESTART IDENTITY CASCADE')

    def truncate_strategy12_accuracy_table(self):
        with connection.cursor() as cursor:
            cursor.execute('TRUNCATE TABLE "strategy_12_column_accuracy" RESTART IDENTITY CASCADE')

    def handle(self, *args, **kwargs):
        total_strategies = 12

        # Truncate strategy-wide match result table
        self.truncate_match_table()
        self.stdout.write(self.style.WARNING("[TRUNCATE] Cleared all records from StrategyWeeklyMatch."))

        # Truncate strategy 12 column accuracy table
        self.truncate_strategy12_accuracy_table()
        self.stdout.write(self.style.WARNING("[TRUNCATE] Cleared all records from FactorStrategy12AllColumnAccuracyDetails."))

        for strategy_id in range(1, total_strategies + 1):
            strategy_name = f"Strategy {strategy_id}"
            current_model = getattr(models, f'FactorStrategy{strategy_id}SnapshotCurrentWeek')
            previous_model = getattr(models, f'FactorStrategy{strategy_id}SnapshotPrevWeek')

            current_data = {obj.t: obj for obj in current_model.objects.all()}
            previous_data = {obj.t: obj for obj in previous_model.objects.all()}

            if strategy_id == 12:
                columns_to_compare = ['oi', 'bal_usdt', 'bal_usdc', 'fut_oi_stablecoin_bal']
            elif strategy_id in [9, 10]:
                columns_to_compare = ['price_coinbase_premium_ccxt']
            else:
                sample = current_model.objects.first()
                if not sample:
                    self.stdout.write(self.style.WARNING(f"{strategy_name}: No current data to compare."))
                    continue
                columns_to_compare = [f.name for f in sample._meta.fields if f.name not in ('id', 't')]

            total = 0
            matched = 0
            matching_timestamps = []
            column_wise_match = {col: 0 for col in columns_to_compare}

            for t, current_row in current_data.items():
                previous_row = previous_data.get(t)
                if not previous_row:
                    continue

                total += 1
                row_matched = True

                for col in columns_to_compare:
                    cur_val = getattr(current_row, col, None)
                    prev_val = getattr(previous_row, col, None)
                    if cur_val == prev_val and cur_val is not None:
                        column_wise_match[col] += 1
                    else:
                        row_matched = False

                if row_matched:
                    matched += 1
                matching_timestamps.append(t)

            time_start = min(matching_timestamps) if matching_timestamps else None
            time_end = max(matching_timestamps) if matching_timestamps else None

            # ✅ Save column-wise accuracy for strategy 12
            if strategy_id == 12 and total > 0:
                for col in columns_to_compare:
                    accuracy = (column_wise_match[col] / total) * 100
                    models.FactorStrategy12AllColumnAccuracyDetails.objects.create(
                        column_name=col,
                        accuracy_value=accuracy,
                        time_start=time_start,
                        time_end=time_end,
                        calculated_at=now()
                    )

            # Average match logic
            if strategy_id == 12:
                avg_match = sum(column_wise_match.values()) / (total * len(columns_to_compare)) * 100 if total > 0 else 0
            else:
                avg_match = matched / total * 100 if total > 0 else 0

            models.StrategyWeeklyMatch.objects.create(
                strategy_name=strategy_name,
                weekly_match_metric=avg_match,
                time_start=time_start,
                time_end=time_end,
                calculated_at=now()
            )

            if total > 0:
                self.stdout.write(self.style.SUCCESS(
                    f"{strategy_name}: {avg_match:.2f}% match ({matched}/{total}) — from {time_start} to {time_end}"
                ))
            else:
                self.stdout.write(self.style.WARNING(f"{strategy_name}: No matching timestamps found."))
