from django.core.management.base import BaseCommand
from django.utils.timezone import now
from performance_app.models import StrategySignalAccuracy
from performance_app.models import (
    Strategy1Backtest, Strategy2Backtest, Strategy3Backtest,
    Strategy4Backtest, Strategy5Backtest, Strategy6Backtest,
    Strategy7Backtest, Strategy8Backtest, Strategy9Backtest,
    Strategy10Backtest, Strategy11Backtest, Strategy12Backtest,
)

BACKTEST_MODEL_MAP = {
    1: Strategy1Backtest, 2: Strategy2Backtest, 3: Strategy3Backtest,
    4: Strategy4Backtest, 5: Strategy5Backtest, 6: Strategy6Backtest,
    7: Strategy7Backtest, 8: Strategy8Backtest, 9: Strategy9Backtest,
    10: Strategy10Backtest, 11: Strategy11Backtest, 12: Strategy12Backtest,
}

class Command(BaseCommand):
    help = "Compare signal vs backtest_signal for all 12 strategies and store match % into DB"

    def handle(self, *args, **options):
        StrategySignalAccuracy.objects.all().delete()  # Optional: clear old results

        for strategy_id, model_class in BACKTEST_MODEL_MAP.items():
            try:
                qs = model_class.objects.values_list("signal", "backtest_signal")
                total = 0
                match = 0

                for signal, backtest_signal in qs:
                    if signal is not None and backtest_signal is not None:
                        total += 1
                        if signal == backtest_signal:
                            match += 1

                if total == 0:
                    match_pct = 0.0
                    mismatch_pct = 0.0
                    self.stderr.write(f" No data to compare for strategy {strategy_id}")
                else:
                    match_pct = round((match / total) * 100, 2)
                    mismatch_pct = round(100 - match_pct, 2)

                StrategySignalAccuracy.objects.update_or_create(
                    strategy_id=strategy_id,
                    defaults={
                        "match_percent": match_pct,
                        "mismatch_percent": mismatch_pct,
                        "calculated_at": now(),
                    },
                )

                self.stdout.write(self.style.SUCCESS(
                    f" Strategy {strategy_id}: {match_pct:.2f}% match, {mismatch_pct:.2f}% mismatch"
                ))

            except Exception as e:
                self.stderr.write(f" Error comparing signals for strategy {strategy_id}: {e}")
