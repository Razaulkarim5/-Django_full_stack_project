from django.urls import path
from . import views
from django.urls import path
from django.views.generic import RedirectView
from . import views
from django.contrib.auth import views as auth_views
from django.contrib import admin

urlpatterns = [
    

    path('', views.root_redirect, name='root'),
    path('admin/', admin.site.urls),
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
  
    # Dashboard & main pages
    path('dashboard/', views.dashboard_view, name='dashboard'),

    path('slipage_report/', views.slipage_report, name='slipage_report'),
    path('api/slippage-data/', views.slippage_data_api, name='slippage_data_api'),
    path('strategy_performance/', views.strategy_performance, name='strategy_performance'),
    path('data-accuracy/', views.data_accuracy_view, name='data_accuracy'),
    path('signal_accuracy/', views.signal_accuracy_view, name='signal_accuracy'),
    # urls.py
    path("fetch_mismatches/<int:strategy_id>/", views.fetch_mismatches, name="fetch_mismatches"),
    path('symbol-position/', views.symbol_position_view, name='symbol_position'),
    path("update-data/", views.update_data_view, name="update_data"),
 
]


  

