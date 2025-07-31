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
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetConfirmView, PasswordChangeView
)



from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash



User = get_user_model()




from django.contrib.auth.hashers import check_password

from django.contrib.admin.views.decorators import staff_member_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.csrf import csrf_exempt



from django.db.models.signals import post_save
from django.dispatch import receiver



from .forms import (
    CustomSignupForm, CustomLoginForm, CustomPasswordResetForm,
    CustomSetPasswordForm, CustomPasswordChangeForm
)
from .models import (
    SlippageReport,  StrategySignalAccuracy,UserProfile,StrategyWeeklyMatch
)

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
        raw_pass = form.cleaned_data.get('password1')

        # ✅ Use update_or_create to prevent IntegrityError
        #UserProfile.objects.update_or_create(user=new_user, defaults={'raw_password': raw_pass},username=new_user.username )
        UserProfile.objects.update_or_create(
            user=new_user,
            defaults={
                'raw_password': raw_pass,
                'username': new_user.username
            }
        )


        messages.success(request, f"Account successfully created for user: {new_user.username}")
        return redirect('signup')  # or same page depending on your flow

    elif request.method == 'POST':
        messages.error(request, " Please correct the errors.")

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
    data = StrategySignalAccuracy.objects.all().order_by("strategy_id")
    return render(request, "performapp/signal_accuracy.html", {"data": data})


@login_required
@csrf_exempt
def update_data_view(request):
    if request.method == 'POST':
        commands = [
            "fetch_coinbase_hourly_data_benchmark",
            "fetch_data_from_server",
            "load+calculate_slippage",
            "combine_equity_together_calculation",
            "calculate_monthly_performance",
            "calculate_and_store_strategy_base_slippage",
            "compare_signals",
        ]

        logs = []
        for cmd in commands:
            try:
                output = subprocess.check_output(
                    ['python', 'manage.py', cmd],
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding='utf-8',  # ✅ Force Unicode-safe output
                    errors='replace'   # Optional: replace unknown chars with �
                )
                logs.append(f" {cmd} completed:\n{output}")
            except subprocess.CalledProcessError as e:
                logs.append(f" {cmd} failed:\n{e.output}")

        return JsonResponse({'status': 'done', 'logs': logs})

    return render(request, 'performapp/update.html')  # Your update page






@staff_member_required
def manage_account_view(request):
    admin_user = request.user  # logged-in admin

    if request.method == 'POST':
        action_type = request.POST.get('action_type')

        # Step 1: Verify Target User's Identity
        if 'current_password' in request.POST:
            current_username = request.POST.get('current_username', '').strip()
            current_email = request.POST.get('current_email', '').strip()
            current_password = request.POST.get('current_password')

            # Find user by username or email
            try:
                if current_username:
                    target_user = User.objects.get(username=current_username)
                elif current_email:
                    target_user = User.objects.get(email=current_email)
                else:
                    raise User.DoesNotExist
            except User.DoesNotExist:
                messages.error(request, "❌ Target user not found.")
                return redirect('manage_account')

            # Validate password of target user
            if not target_user.check_password(current_password):
                messages.error(request, "❌ Incorrect password for target user.")
                return redirect('manage_account')

            # ✅ Verified: Proceed to confirmation (especially for delete)
            if action_type == 'delete':
                return render(request, 'performapp/manage_account.html', {
                    'verified_action': 'delete',
                    'target_user_id': target_user.id,
                    'target_username': target_user.username,
                    'ask_confirm_delete': True
                })

            # Allow update actions to apply on **admin themselves** only (for security)
            return render(request, 'performapp/manage_account.html', {
                'verified_action': action_type,
                'target_user_id': admin_user.id
            })

        # Step 2: Admin confirms deletion
        elif action_type == 'delete' and request.POST.get('confirm_delete') == 'yes':
            target_user_id = request.POST.get('target_user_id')
            try:
                target_user = User.objects.get(id=target_user_id)
                target_user.delete()
                messages.success(request, f"✅ Account '{target_user.username}' deleted successfully.")
                return redirect('manage_account')
            except User.DoesNotExist:
                messages.error(request, "❌ User not found for deletion.")
                return redirect('manage_account')

        # Optional: Allow the admin to update **their own** info only
        elif action_type == 'username':
            new_username = request.POST.get('new_username')
            confirm_username = request.POST.get('confirm_new_username')
            if new_username == confirm_username:
                admin_user.username = new_username
                admin_user.save()
                messages.success(request, "✅ Username updated successfully.")
            else:
                messages.error(request, "❌ Username confirmation does not match.")
            return redirect('manage_account')

        elif action_type == 'email':
            new_email = request.POST.get('new_email')
            confirm_email = request.POST.get('confirm_new_email')
            if new_email == confirm_email:
                admin_user.email = new_email
                admin_user.save()
                messages.success(request, "✅ Email updated successfully.")
            else:
                messages.error(request, "❌ Email confirmation does not match.")
            return redirect('manage_account')

        elif action_type == 'password':
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_new_password')
            if new_password == confirm_password:
                admin_user.set_password(new_password)
                admin_user.save()
                update_session_auth_hash(request, admin_user)
                messages.success(request, "✅ Password updated successfully.")
            else:
                messages.error(request, "❌ Password confirmation does not match.")
            return redirect('manage_account')

    return render(request, 'performapp/manage_account.html')





@login_required
def data_accuracy_view(request):
    qs = StrategyWeeklyMatch.objects.all().order_by()

    accuracy_table = [
        {
            "day": row.day.strftime("%b %d, %Y"),
            "time": row.time.strftime("%H:%M"),
            "match": round(row.match_percentage, 1),
            "provider": row.provider_name  # ✅ Include provider name
        } for row in qs
    ]

    # ✅ Weekly provider match accuracy
    weekly_qs = StrategyWeeklyMatch.objects.order_by('week_start', 'provider_name')
    bar_data = [
        {
            "label": row.provider_name,
            "match": float(row.match_percentage),
            "week": row.week_start.strftime("%b %d, %Y")
        } for row in weekly_qs
    ]

    return render(request, 'performapp/Check_data.html', {
        "accuracy_table": accuracy_table,
        "bar_data": bar_data,
    })

