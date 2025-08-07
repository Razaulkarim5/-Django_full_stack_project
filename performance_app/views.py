


import calendar
import logging
import subprocess
from collections import defaultdict
from math import sqrt

import pandas as pd
import plotly.graph_objects as go
from plotly.offline import plot

from django.apps import apps
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator



from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash



User = get_user_model()


from datetime import datetime
from django.utils.timezone import now

from django.contrib.auth.hashers import check_password

from django.contrib.admin.views.decorators import staff_member_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.csrf import csrf_exempt

from django.utils.dateparse import parse_date
from django.db.models import F


from django.db.models.signals import post_save
from django.dispatch import receiver



from .forms import (
    CustomSignupForm, CustomLoginForm,
)
from .models import (
    SlippageReport,  StrategyWeeklyMatch,SymbolPosition,FactorStrategy12AllColumnAccuracyDetails
)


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



def root_redirect(request):
    logout(request)  # Force logout every time you hit "/"
    return redirect('login')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')  # Already logged in

    form = CustomLoginForm(data=request.POST or None, request=request)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('dashboard')
    elif request.method == 'POST':
        messages.error(request, "Invalid username or password. Please try again.")
    
    return render(request, 'performapp/auth.html', {'form': form, 'form_type': 'login'})





@staff_member_required
def signup_view(request):
    form = CustomSignupForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        new_user = form.save()
        messages.success(request, f"✅ Account successfully created for user: {new_user.username}")
        return redirect('signup')  # redirect or go to login page, up to you

    elif request.method == 'POST':
        messages.error(request, "❌ Please correct the errors in the form.")

    return render(request, 'performapp/manage_account.html', {'form': form, 'form_type': 'signup'})

# Optional custom logout (if you need to show a message)
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')







@login_required
def dashboard_view(request):
    return render(request, 'performapp/home.html')

@login_required
def symbol_position_view(request):
    positions = SymbolPosition.objects.order_by('-timestamp')  # latest first
    return render(request, 'performapp/symbol_position.html', {'positions': positions})


@login_required
def slipage_report(request):
    # Get distinct symbols like BTC, ETH
    symbols = (
        SlippageReport.objects
        .values_list('symbol', flat=True)
        .distinct()
        .order_by('symbol')
    )

    selected_symbol = request.GET.get('coin')
    default_symbol = selected_symbol or symbols.first()

    slippage_data = (
        SlippageReport.objects
        .filter(symbol=default_symbol)
        .order_by('-signal_time')[:100]
    )

    return render(request, 'performapp/slipage_report.html', {
        'symbols': symbols,
        'selected_symbol': default_symbol,
        'slippage_data': slippage_data,
    })

@login_required
def slippage_data_api(request):
    symbol = request.GET.get("coin")

    queryset = SlippageReport.objects.filter(symbol=symbol).order_by("-signal_time")

    # Deduplicate by tuple of values
    seen = set()
    unique_rows = []

    for row in queryset:
        key = (
            row.signal_time,
            row.transacted_time,
            row.price_during_signal,
            row.price_after_transacted,
            row.amount,
            row.order_type,
        )
        if key not in seen:
            seen.add(key)
            unique_rows.append(row)

    data = [{
        'signal_time': r.signal_time,
        'transacted_time': r.transacted_time,
        'price_during_signal': r.price_during_signal,
        'price_after_transacted': r.price_after_transacted,
        'order_type': r.order_type,
        'fee': r.fee,
        'amount': r.amount,
        'direction': r.direction,
        'slippage': r.slippage,
        'slippage_percentage': r.slippage_percentage,
        'symbol': r.symbol,
    } for r in unique_rows[:1000]]

    return JsonResponse(data, safe=False)





@login_required
def strategy_performance(request):
    from performance_app.models import (
        Strategy1Equity, Strategy2Equity, Strategy3Equity, Strategy4Equity, Strategy5Equity,
        Strategy6Equity, Strategy7Equity, Strategy8Equity, Strategy9Equity, Strategy10Equity, Strategy11Equity, Strategy12Equity,
        Strategy1MonthlyPerformance, Strategy2MonthlyPerformance, Strategy3MonthlyPerformance,
        Strategy4MonthlyPerformance, Strategy5MonthlyPerformance, Strategy6MonthlyPerformance,
        Strategy7MonthlyPerformance, Strategy8MonthlyPerformance, Strategy9MonthlyPerformance,
        Strategy10MonthlyPerformance, Strategy11MonthlyPerformance, Strategy12MonthlyPerformance,SlippageReport_strategybase
    )

    strategy_model_map = {
        "1_equity": Strategy1Equity,
        "2_equity": Strategy2Equity,
        "3_equity": Strategy3Equity,
        "4_equity": Strategy4Equity,
        "5_equity": Strategy5Equity,
        "6_equity": Strategy6Equity,
        "7_equity": Strategy7Equity,
        "8_equity": Strategy8Equity,
        "9_equity": Strategy9Equity,
        "10_equity": Strategy10Equity,
        "11_equity": Strategy11Equity,
        "12_equity": Strategy12Equity,
    }

    monthly_model_map = {
        "1_equity": Strategy1MonthlyPerformance,
        "2_equity": Strategy2MonthlyPerformance,
        "3_equity": Strategy3MonthlyPerformance,
        "4_equity": Strategy4MonthlyPerformance,
        "5_equity": Strategy5MonthlyPerformance,
        "6_equity": Strategy6MonthlyPerformance,
        "7_equity": Strategy7MonthlyPerformance,
        "8_equity": Strategy8MonthlyPerformance,
        "9_equity": Strategy9MonthlyPerformance,
        "10_equity": Strategy10MonthlyPerformance,
        "11_equity": Strategy11MonthlyPerformance,
        "12_equity": Strategy12MonthlyPerformance,
    }

    
    selected_symbol = request.GET.get("symbol", "none")
    selected_year = request.GET.get("year")

    available_symbols = ["BTC", "ETH"]
    available_symbols.insert(0, "none")
    available_strategies = list(strategy_model_map.keys())
    default_strategy = available_strategies[11] 
    available_strategies.insert(0, "none")
    strategy_id = request.GET.get("strategy", default_strategy)

    full_years_qs = Strategy1Equity.objects.values_list('time', flat=True)
    all_years = sorted(set(pd.to_datetime(full_years_qs).year))
    if not selected_year or not selected_year.isdigit():
        selected_year = max(all_years) if all_years else 2025
    else:
        selected_year = int(selected_year)

    df = pd.DataFrame()
    equity_ii_label = "Equity II"
    monthly_table_rows = []

    if strategy_id != 'none':
        try:
            clean_id = strategy_id.replace("_equity", "")
            strategy_model = strategy_model_map.get(strategy_id)
            if strategy_model:
                df = pd.DataFrame.from_records(
                    strategy_model.objects.filter(time__year__gte=selected_year)
                    .values('time', 'equity_strategy', 'equity_iii', 'equity_i_eth', 'equity_i_btc', 'pnl', 'symbol','signal_t_1')
                    .order_by('time')
                )

                df['time'] = pd.to_datetime(df['time']).dt.tz_localize(None)
                df['pnl'] = df['pnl'].astype(float)
                df['year'] = df['time'].dt.year
                df['time'] = df['time'].dt.strftime('%Y-%m-%dT%H:%M:%S')
                df['dropdown'] = df['equity_strategy'].cummax() - df['equity_strategy']
                max_dd = df['dropdown'].max()

                sharpe_ratio = round((df['pnl'].mean() / df['pnl'].std()) * sqrt(365 * 24), 3) if df['pnl'].std() != 0 else 0
                calmar_ratio = round((df['pnl'].mean() * 365) / max_dd, 3) if max_dd != 0 else 0
                total_return = round(df['pnl'].cumsum().iloc[-1], 3)
                annual_return = round(df['pnl'].mean() * 365 * 24, 3)

                equity_ii_label = f"Strategy {clean_id}"

                month_model = monthly_model_map.get(strategy_id)
                if month_model:
                    df_month = pd.DataFrame.from_records(
                        month_model.objects.filter(year__gte=selected_year)
                        .values('id', 'year', 'month', 'monthly_return_pct')
                    )

                    if not df_month.empty:
                        df_month['month'] = pd.to_datetime(df_month['month']) + pd.Timedelta(hours=8)
                        df_month['year'] = df_month['month'].dt.year
                        df_month['month_num'] = df_month['month'].dt.month
                        df_month['month_abbr'] = df_month['month'].dt.month.apply(lambda x: calendar.month_abbr[x])
                        df_month = df_month.sort_values(['year', 'month_num', 'month'], ascending=[False, True, False])
                        df_latest = df_month.drop_duplicates(subset=['year', 'month_num'])

                        monthly_data = defaultdict(lambda: {m: None for m in calendar.month_abbr[1:]})
                        for _, row in df_latest.iterrows():
                            y = row['year']
                            m_abbr = row['month_abbr']
                            monthly_data[y][m_abbr] = round(row['monthly_return_pct'] , 2)

                        for y in sorted(monthly_data.keys(), reverse=True):
                            row_dict = {'year': y}
                            row_dict.update(monthly_data[y])
                            monthly_table_rows.append(row_dict)

                
                slippage_qs = SlippageReport_strategybase.objects.filter(strategy_id=int(clean_id))
                slippage_data = list(slippage_qs.values(
                    'signal_time', 'backtest_time', 'signal_price', 'backtest_price',
                    'side', 'amount', 'order_type', 'slippage', 'slippage_pct'
                ))        
                total_slippage = sum([float(row['slippage']) for row in slippage_data if row['slippage'] is not None])
                return render(request, 'performapp/strategy_performance.html', {
                    'equity_data': df.to_dict(orient='records'),
                    'sharpe_ratio': sharpe_ratio,
                    'calmar_ratio': calmar_ratio,
                    'annual_return': annual_return,
                    'total_return': total_return,
                    'number_of_trades': len(df),
                    'maximum_dropdown':max_dd,
                    'slippage': 0,
                    'beta': 0,
                    'years': all_years,
                    'available_strategies': available_strategies,
                    'selected_strategy': strategy_id,
                    'available_symbols': available_symbols,
                    'selected_symbol': selected_symbol,
                    'selected_year': selected_year,
                    'monthly_table_rows': monthly_table_rows,
                    'month_names': ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                    'equity_ii_label': equity_ii_label,
                    'slippage_data': slippage_data,
                    'total_slippage': round(total_slippage, 4),
                })
        except Exception:
            pass

    return render(request, 'performapp/strategy_performance.html', {
        'equity_data': [],
        'sharpe_ratio': 0,
        'calmar_ratio': 0,
        'total_return': 0,
        'annual_return': 0,
        'number_of_trades': 0,
        'maximum_dropdown':0,
        'slippage': 0,
        'beta': 0,
        'years': all_years,
        'available_strategies': available_strategies,
        'selected_strategy': strategy_id,
        'available_symbols': available_symbols,
        'selected_symbol': selected_symbol,
        'selected_year': selected_year,
        'monthly_table_rows': [],
        'month_names': ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        'equity_ii_label': equity_ii_label,
        'slippage_data': [],
    })


@login_required

def signal_accuracy_view(request):
    start_date_str = request.GET.get("start_date")
    end_date_str = request.GET.get("end_date")

    context = {
        "data": [],
        "start_date": start_date_str,
        "end_date": end_date_str,
    }

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d") if start_date_str else None
    except ValueError:
        start_date = None

    try:
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d") if end_date_str else now()
    except ValueError:
        end_date = now()

    result = []

    for strategy_id, model_class in BACKTEST_MODEL_MAP.items():
        # Determine full available range if no start_date
        if not start_date:
            first = model_class.objects.order_by("time").first()
            last = model_class.objects.order_by("-time").first()
            if not first or not last:
                # No data at all → still append with 0%
                result.append({
                    "strategy_id": strategy_id,
                    "match_percent": 0.00,
                    "mismatch_percent": 0.00,
                    "calculated_at": now(),
                })
                continue
            strategy_start = first.time.date()
            strategy_end = last.time.date()
        else:
            strategy_start = start_date.date()
            strategy_end = end_date.date()

        # Query and calculate accuracy
        qs = model_class.objects.filter(time__date__gte=strategy_start, time__date__lte=strategy_end)
        total = match = 0
        for row in qs:
            if row.signal is not None and row.backtest_signal is not None:
                total += 1
                if row.signal == row.backtest_signal:
                    match += 1

        match_pct = round((match / total) * 100, 2) if total else 0.00
        mismatch_pct = round(100 - match_pct, 2) if total else 0.00

        result.append({
            "strategy_id": strategy_id,
            "match_percent": match_pct,
            "mismatch_percent": mismatch_pct,
            "calculated_at": now(),
        })

    # Ensure result is sorted by strategy ID
    result.sort(key=lambda x: x["strategy_id"])
    context["data"] = result

    return render(request, "performapp/signal_accuracy.html", context)



@login_required

def update_data_view(request):
    if request.method == 'POST':
        commands = [
            "fetch_coinbase_hourly_data_benchmark",
            "fetch_data_from_server",
            "load+calculate_slippage",
            "combine_equity_together_calculation",
            "calculate_monthly_performance",
            "calculate_and_store_strategy_base_slippage",
            "fetch_factor_snapshots",
            "calculate_factor_dataaccuracy",
            "fetch_and_store_symbol_position_data",
        ]

        logs = []
        for cmd in commands:
            try:
                output = subprocess.check_output(
                    ['python', 'manage.py', cmd],
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding='utf-8',
                    errors='replace'
                )
                logs.append(f" {cmd} completed:\n{output}")
            except subprocess.CalledProcessError as e:
                logs.append(f" {cmd} failed:\n{e.output}")

        return JsonResponse({'status': 'done', 'logs': logs})

    return render(request, 'performapp/update.html')

@login_required

def fetch_mismatches(request, strategy_id):
    model = BACKTEST_MODEL_MAP.get(strategy_id)
    if not model:
        return JsonResponse({"rows": []}, status=400)

    start_date_str = request.GET.get("start_date")
    end_date_str = request.GET.get("end_date")

    try:
        if start_date_str:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
        else:
            start_date = None

        if end_date_str:
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
        else:
            end_date = None
    except ValueError:
        return JsonResponse({"rows": []}, status=400)

    qs = model.objects.exclude(signal=F("backtest_signal"))

    # Apply date filtering
    if start_date:
        qs = qs.filter(time__date__gte=start_date.date())
    if end_date:
        qs = qs.filter(time__date__lte=end_date.date())

    rows = [
        {
            "time": row.time.strftime("%Y-%m-%d %H:%M"),
            "signal": row.signal,
            "backtest_signal": row.backtest_signal
        }
        for row in qs.order_by("time")
    ]

    return JsonResponse({"rows": rows})



@login_required

def data_accuracy_view(request):
    qs = StrategyWeeklyMatch.objects.all().order_by('-calculated_at')

    accuracy_table = [
        {
            "strategy": row.strategy_name,
            "match": round(row.weekly_match_metric, 1),
            "start": row.time_start.strftime("%b %d, %Y %H:%M") if row.time_start else "N/A",
            "end": row.time_end.strftime("%b %d, %Y %H:%M") if row.time_end else "N/A",
            "calculated": row.calculated_at.strftime("%b %d, %Y %H:%M"),
        } for row in qs
    ]

    # Bar chart data
    bar_data = [
        {
            "label": row.strategy_name,
            "match": float(row.weekly_match_metric),
            "calculated": row.calculated_at.strftime("%b %d, %Y")
        } for row in qs
    ]

    # NEW: Strategy 12 column-level accuracy
    strategy12_details = FactorStrategy12AllColumnAccuracyDetails.objects.all().order_by('id')

    return render(request, 'performapp/Check_data.html', {
        "accuracy_table": accuracy_table,
        "bar_data": bar_data,
        "strategy12_details": strategy12_details,  # pass to template
    })