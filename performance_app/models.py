from django.db import models

from django.contrib.auth.models import User

from decimal import Decimal



class SlippageReport(models.Model):
    signal_time = models.DateTimeField(null=True, blank=True)
    transacted_time = models.DateTimeField(null=True, blank=True)
    price_during_signal = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    price_after_transacted = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    order_type = models.CharField(max_length=20, null=True, blank=True)
    fee = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    symbol = models.CharField(max_length=20, null=True, blank=True)
    amount = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    slippage = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    direction = models.CharField(max_length=4, choices=[("BUY", "Buy"), ("SELL", "Sell")], null=True, blank=True)
    slippage_percentage = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)



    def __str__(self):
        return f"{self.signal_time} | {self.symbol} | {self.direction}"





class StrategyBase(models.Model):
    amount = models.DecimalField(max_digits=20, decimal_places=8,null=True,blank=True)
    closed_at = models.DateTimeField(null=True)
    entry_price = models.DecimalField(max_digits=20, decimal_places=8,null=True,blank=True)
    exit_price = models.DecimalField(max_digits=20, decimal_places=8,null=True,blank=True)
    opened_at = models.DateTimeField(null=True ,blank=True)
    pnl = models.DecimalField(max_digits=20, decimal_places=8,null=True,blank=True)
    class Meta:
        abstract = True  # ✅ Don't create a table for this base


class Strategy1(StrategyBase):
    class Meta:
        db_table = 'strategy_1'

class Strategy2(StrategyBase):
    class Meta:
        db_table = 'strategy_2'

class Strategy3(StrategyBase):
    class Meta:
        db_table = 'strategy_3'

class Strategy4(StrategyBase):
    class Meta:
        db_table = 'strategy_4'

class Strategy5(StrategyBase):
    class Meta:
        db_table = 'strategy_5'

class Strategy6(StrategyBase):
    class Meta:
        db_table = 'strategy_6'

class Strategy7(StrategyBase):
    class Meta:
        db_table = 'strategy_7'

class Strategy8(StrategyBase):
    class Meta:
        db_table = 'strategy_8'

class Strategy9(StrategyBase):
    class Meta:
        db_table = 'strategy_9'

class Strategy10(StrategyBase):
    class Meta:
        db_table = 'strategy_10'

class Strategy11(StrategyBase):
    class Meta:
        db_table = 'strategy_11'
class Strategy12(StrategyBase):
    class Meta:
        db_table = 'strategy_12'




class Order(models.Model):
    amount = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    fee = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    trade_id = models.CharField(max_length=50, null=True, blank=True)  # corresponds to `id` in CSV
    price_during_signal = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    symbol = models.CharField(max_length=20, null=True, blank=True)
    transacted_time = models.DateTimeField(null=True, blank=True)
    price_after_transacted = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    order_type = models.CharField(max_length=20, null=True, blank=True)

    # New fields
    total_order_value = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    fee_ratio = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)

    def __str__(self):
        return f"{self.symbol}  {self.transacted_time} - {self.amount}"
    






class CoinbaseHourData(models.Model):
    symbol = models.CharField(max_length=10)  # e.g., 'BTC', 'ETH', 'SOL'
    time = models.DateTimeField()
    close = models.FloatField()
    '''  pct_change = models.FloatField()
    equity_i = models.FloatField()'''

    class Meta:
        db_table = 'coinbase_hour_data'
        indexes = [
            models.Index(fields=['symbol', 'time']),
        ]
        ordering = ['symbol', 'time']





# Abstract base model for all strategy equity tables
class StrategyBaseEquity(models.Model):
    time = models.DateTimeField()
    symbol = models.CharField(max_length=20)
    pct_change_eth = models.FloatField(null=True, blank=True)
    pct_change_btc = models.FloatField(null=True, blank=True)
    signal = models.SmallIntegerField(null=True, blank=True)  # -1, 0, +1
    signal_t_1 = models.SmallIntegerField(null=True, blank=True)
    pnl = models.FloatField(null=True, blank=True)
    equity_strategy = models.FloatField(null=True, blank=True)
    benchmark_price_Eth = models.FloatField(null=True, blank=True)
    benchmark_price_BTC = models.FloatField(null=True, blank=True)
    
    #equity_ii = models.FloatField(null=True, blank=True)
    customized_price_iii = models.FloatField(null=True, blank=True)
    pct_change_iii = models.FloatField(null=True, blank=True)
    pnl_iii = models.DecimalField(max_digits=20, decimal_places=8,null=True,blank=True)
    equity_iii = models.FloatField(null=True, blank=True)
    price_strategies = models.FloatField(null=True, blank=True)
    equity_i_eth = models.FloatField(null=True, blank=True)
    equity_i_btc = models.FloatField(null=True, blank=True)


    class Meta:
        abstract = True
        managed = False  # No migrations will be run

# Individual strategy models (map to physical tables like 'strategy_1', 'strategy_2', etc.)
class Strategy1Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_1_equity"

class Strategy2Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_2_equity"

class Strategy3Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_3_equity"

class Strategy4Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_4_equity"

class Strategy5Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_5_equity"

class Strategy6Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_6_equity"

class Strategy7Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_7_equity"

class Strategy8Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_8_equity"

class Strategy9Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_9_equity"

class Strategy10Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_10_equity"

class Strategy11Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_11_equity"

class Strategy12Equity(StrategyBaseEquity):
    class Meta:
        db_table = "strategy_12_equity"




class ALLStrategies(models.Model):
    id = models.AutoField(primary_key=True)
    symbol = models.CharField(max_length=50)  # e.g., "BTC/USDT:USDT"
    factor = models.CharField(max_length=150)
    resolution = models.CharField(max_length=20)  # e.g., "HOURLY"
    strategy = models.JSONField()  # parsed JSON like {'name': 'BBandDiff', 'params': {...}}
    trigger_minute = models.IntegerField()  # maps to triggerMinute
    papertrade = models.BooleanField(default=False)
    disabled = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.symbol} - {self.factor}"

# 📦 performance_app/models.py



# 🔁 Shared abstract base
class BaseMonthlyPerformance(models.Model):
    year = models.IntegerField()
    month =  models.DateTimeField()  # use first day of the month or month end
    monthname = models.CharField(max_length=10,null=True, blank=True)
    symbol = models.CharField(max_length=10)
    equity_strategy = models.FloatField(null=True, blank=True)
    monthly_return_pct = models.FloatField(null=True, blank=True)

    class Meta:
        abstract = True
        ordering = ['year', 'month']

# ✅ Strategy 1 to 12 monthly performance tables
class Strategy1MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy2MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy3MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy4MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy5MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy6MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy7MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy8MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy9MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy10MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy11MonthlyPerformance(BaseMonthlyPerformance):
    pass

class Strategy12MonthlyPerformance(BaseMonthlyPerformance):
    pass





class SlippageReport_strategybase(models.Model):
    strategy_id = models.IntegerField()  # ID or enum for strategy number (e.g., 1–12)
    symbol = models.CharField(max_length=10)  # e.g., 'BTC', 'ETH'

    backtest_time = models.DateTimeField()     # When simulated order was triggered
    signal_time = models.DateTimeField()       # When strategy gave the signal

    side = models.CharField(max_length=4, choices=[('BUY', 'BUY'), ('SELL', 'SELL')])
    
    backtest_price = models.DecimalField(max_digits=20, decimal_places=8)  # Simulated price
    signal_price = models.DecimalField(max_digits=20, decimal_places=8)    # Actual market price at signal time

    order_type = models.CharField(max_length=20)  # 'Market', 'Limit', etc.
    amount = models.DecimalField(max_digits=20, decimal_places=8)  # Trade size in units (e.g., BTC)

    slippage = models.DecimalField(max_digits=20, decimal_places=8)       # Absolute price diff
    slippage_pct = models.DecimalField(max_digits=10, decimal_places=4)   # % slippage

  
    class Meta:
        verbose_name = "Slippage Report"
        indexes = [
            models.Index(fields=["strategy_id", "symbol", "backtest_time"]),
        ]

    def __str__(self):
        return f"{self.strategy_id} | {self.symbol} | {self.side} | {self.backtest_time.strftime('%Y-%m-%d %H:%M')}"





# Abstract base model for backtests (shared structure)
class StrategyBaseBacktest(models.Model):
    time = models.DateTimeField()                      # corresponds to column 't'
    close = models.FloatField(null=True, blank=True)   # closing price
    backtest_signal = models.SmallIntegerField(null=True, blank=True)  # 1 or 0
    signal = models.SmallIntegerField(null=True, blank=True)           # 1 or 0
    signal_price = models.FloatField(null=True, blank=True)
    amount = models.FloatField(null=True, blank=True)

    class Meta:
        abstract = True
        managed = False  # Don't auto-migrate this unless needed

# Concrete backtest tables for 12 strategies
class Strategy1Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_1_backtest"

class Strategy2Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_2_backtest"

class Strategy3Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_3_backtest"

class Strategy4Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_4_backtest"

class Strategy5Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_5_backtest"

class Strategy6Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_6_backtest"

class Strategy7Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_7_backtest"

class Strategy8Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_8_backtest"

class Strategy9Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_9_backtest"

class Strategy10Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_10_backtest"

class Strategy11Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_11_backtest"

class Strategy12Backtest(StrategyBaseBacktest):
    class Meta:
        db_table = "strategy_12_backtest"




class StrategySignalAccuracy(models.Model):
    strategy_id = models.PositiveSmallIntegerField()  # e.g., 1 to 12
    match_percent = models.FloatField()               # % of rows where backtest_signal == signal
    mismatch_percent = models.FloatField()            # % of rows where they differ

    calculated_at = models.DateTimeField(auto_now_add=True)  # timestamp when calculated

    class Meta:
        db_table = "strategy_signal_accuracy"
        verbose_name = "Strategy Signal Accuracy"
        verbose_name_plural = "Strategy Signal Accuracies"




class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    raw_password = models.CharField(max_length=128, blank=True, null=True)
    username = models.CharField(max_length=150, blank=True, null=True)  # ✅ New column

    def __str__(self):
        return self.user.username






# Abstract base model for all factor strategy tables
class FactorStrategySnapshotBase(models.Model):
    t = models.DateTimeField()
    close_x = models.FloatField(null=True, blank=True)
    close_y = models.FloatField(null=True, blank=True)
    price_coinbase_premium_ccxt = models.FloatField(null=True, blank=True)
    

    class Meta:
        abstract = True


class FactorStrategy1Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_1_snapshot'

class FactorStrategy2Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_2_snapshot'

class FactorStrategy3Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_3_snapshot'

class FactorStrategy4Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_4_snapshot'

class FactorStrategy5Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_5_snapshot'

class FactorStrategy6Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_6_snapshot'

class FactorStrategy7Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_7_snapshot'

class FactorStrategy8Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_8_snapshot'

class FactorStrategy9Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_9_snapshot'

class FactorStrategy10Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_10_snapshot'

class FactorStrategy11Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_11_snapshot'

class FactorStrategy12Snapshot(FactorStrategySnapshotBase):
    class Meta:
        db_table = 'factor_strategy_12_snapshot'




class FactorStrategySnapshotBasePrevious(models.Model): 
    t = models.DateTimeField()
    close_x = models.FloatField(null=True, blank=True)
    close_y = models.FloatField(null=True, blank=True)
    price_coinbase_premium_ccxt = models.FloatField(null=True, blank=True)

    class Meta:
        abstract = True
class PreviousStrategy1Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 1 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_1_snapshot'


class PreviousStrategy2Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 2 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_2_snapshot'


class PreviousStrategy3Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 3 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_3_snapshot'


class PreviousStrategy4Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 4 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_4_snapshot'


class PreviousStrategy5Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 5 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_5_snapshot'


class PreviousStrategy6Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 6 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_6_snapshot'


class PreviousStrategy7Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 7 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_7_snapshot'


class PreviousStrategy8Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 8 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_8_snapshot'


class PreviousStrategy9Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 9 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_9_snapshot'


class PreviousStrategy10Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 10 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_10_snapshot'


class PreviousStrategy11Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 11 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_11_snapshot'


class PreviousStrategy12Snapshot(FactorStrategySnapshotBasePrevious):
    name = models.CharField(default='PreviousStrategy 12 Snapshot', max_length=50)

    class Meta:
        db_table = 'previous_strategy_12_snapshot'






class StrategyWeeklyMatch(models.Model):
    strategy_name = models.CharField(max_length=100)
    weekly_match_metric = models.FloatField()
    calculated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.strategy_name} - {self.weekly_match_metric:.2f}%"
