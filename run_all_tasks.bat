@echo off
setlocal

echo 🔁 Weekly pipeline started at %date% %time% >> weekly_run_log.txt

cd /d "C:\project2025\bit_coin_strategy_performance\Web_application_bitcoin\strategy_performance"

python manage.py fetch_coinbase_hourly_data_benchmark >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py fetch_data_from_server >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py load+calculate_slippage >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py combine_equity_together_calculation >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py calculate_monthly_performance >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py calculate_and_store_strategy_base_slippage >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py fetch_factor_snapshots >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py calculate_factor_dataaccuracy >> weekly_run_log.txt 2>&1
timeout /t 20

python manage.py fetch_and_store_symbol_position_data >> weekly_run_log.txt 2>&1
timeout /t 20

echo ✅ Weekly pipeline finished at %date% %time% >> weekly_run_log.txt
