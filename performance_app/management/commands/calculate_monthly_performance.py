
from django.core.management.base import BaseCommand
import pandas as pd
from performance_app.models import (
    Strategy1Equity, Strategy2Equity, Strategy3Equity, Strategy4Equity,
    Strategy5Equity, Strategy6Equity, Strategy7Equity, Strategy8Equity,
    Strategy9Equity, Strategy10Equity, Strategy11Equity, Strategy12Equity,
    Strategy1MonthlyPerformance, Strategy2MonthlyPerformance, Strategy3MonthlyPerformance, Strategy4MonthlyPerformance,
    Strategy5MonthlyPerformance, Strategy6MonthlyPerformance, Strategy7MonthlyPerformance, Strategy8MonthlyPerformance,
    Strategy9MonthlyPerformance, Strategy10MonthlyPerformance, Strategy11MonthlyPerformance, Strategy12MonthlyPerformance,
)

class Command(BaseCommand):
    help = " Store last equity per month using actual last row and calculate return from previous month's last row"

    def handle(self, *args, **kwargs):
        strategy_equity_models = [
            (1, Strategy1Equity, Strategy1MonthlyPerformance),
            (2, Strategy2Equity, Strategy2MonthlyPerformance),
            (3, Strategy3Equity, Strategy3MonthlyPerformance),
            (4, Strategy4Equity, Strategy4MonthlyPerformance),
            (5, Strategy5Equity, Strategy5MonthlyPerformance),
            (6, Strategy6Equity, Strategy6MonthlyPerformance),
            (7, Strategy7Equity, Strategy7MonthlyPerformance),
            (8, Strategy8Equity, Strategy8MonthlyPerformance),
            (9, Strategy9Equity, Strategy9MonthlyPerformance),
            (10, Strategy10Equity, Strategy10MonthlyPerformance),
            (11, Strategy11Equity, Strategy11MonthlyPerformance),
            (12, Strategy12Equity, Strategy12MonthlyPerformance),
        ]

        for sid, equity_model, monthly_model in strategy_equity_models:
            self.stdout.write(self.style.MIGRATE_HEADING(f" Strategy {sid}: Grouping monthly last-row data..."))

            df = pd.DataFrame.from_records(
                equity_model.objects.all().values('time', 'symbol', 'equity_strategy')
            )
            if df.empty:
                self.stdout.write(self.style.WARNING(f" No data found for Strategy {sid}"))
                continue

            df['time'] = (
                pd.to_datetime(df['time'])
                .dt.tz_localize('UTC')
                .dt.tz_convert('Asia/Kuala_Lumpur')
            )

            df['month_period'] = df['time'].dt.to_period("M")
            df = df.sort_values(['symbol', 'month_period', 'time'])

            # === Step 1: Get last and first row of each month
            monthly_last_rows = df.groupby(['symbol', 'month_period'], as_index=False).tail(1).reset_index(drop=True)
            monthly_first_rows = df.groupby(['symbol', 'month_period'], as_index=False).head(1).reset_index(drop=True)

            # Merge first equity value into last rows
            monthly_last_rows = pd.merge(
                monthly_last_rows,
                monthly_first_rows[['symbol', 'month_period', 'equity_strategy']],
                on=['symbol', 'month_period'],
                how='left',
                suffixes=('', '_first')
            )

            # Sort and shift for previous month equity
            monthly_last_rows = monthly_last_rows.sort_values(['symbol', 'month_period'])
            monthly_last_rows['prev_equity'] = monthly_last_rows.groupby('symbol')['equity_strategy'].shift(1)

            # Calculate return
            monthly_last_rows['monthly_return_pct'] = monthly_last_rows.apply(
                lambda row: (
                    (row['equity_strategy'] - row['prev_equity']) * 100
                    if pd.notnull(row['prev_equity'])
                    else (row['equity_strategy'] - row['equity_strategy_first']) * 100
                ),
                axis=1
            )

            # Add display fields
            monthly_last_rows['year'] = monthly_last_rows['time'].dt.year
            monthly_last_rows['monthname'] = monthly_last_rows['time'].dt.strftime('%B')

            # Print preview
            print(monthly_last_rows[['symbol', 'time', 'equity_strategy', 'prev_equity', 'equity_strategy_first', 'monthly_return_pct']].head())

            # Save to DB
            monthly_model.objects.all().delete()
            records = [
                monthly_model(
                    symbol=row['symbol'],
                    year=row['year'],
                    month=row['time'],
                    equity_strategy=row['equity_strategy'],
                    monthly_return_pct=row['monthly_return_pct'],
                    monthname=row['monthname'],
                )
                for _, row in monthly_last_rows.iterrows()
            ]
            monthly_model.objects.bulk_create(records)
            self.stdout.write(self.style.SUCCESS(f" Strategy {sid}: Saved {len(records)} monthly rows."))

        self.stdout.write(self.style.SUCCESS(" All strategies done."))
