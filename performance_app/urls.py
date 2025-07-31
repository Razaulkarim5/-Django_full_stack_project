from django.urls import path
from . import views
from django.urls import path
from django.views.generic import RedirectView
from . import views
from django.contrib.auth import views as auth_views
from django.contrib import admin

urlpatterns = [
    # Redirect root "/" to login page using RedirectView
    
    path('', views.root_redirect, name='root'),
    path('admin/', admin.site.urls),
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
  # 🔧 Built-in password reset flow with correct names
   # path('forgot/', views.forgot_password_view, name='forgot_password'),
    #path('reset/<uidb64>/<token>/', views.reset_password_view, name='password_reset_confirm'),
   # path('forgot/done/', views.password_reset_done, name='password_reset_done'),
    #path('change/', views.change_password_view, name='change_password'),
    
    # Dashboard & main pages
    path('dashboard/', views.dashboard_view, name='dashboard'),

    path('slipage_report/', views.slipage_report, name='slipage_report'),
    path('api/slippage-data/', views.slippage_data_api, name='slippage_data_api'),
    path('strategy_performance/', views.strategy_performance, name='strategy_performance'),
    path('data-accuracy/', views.data_accuracy_view, name='data_accuracy'),
    path('signal_accuracy/', views.signal_accuracy_view, name='signal_accuracy'),
    path("update-data/", views.update_data_view, name="update_data"),
    path("manage-account/", views.manage_account_view, name="manage_account"),

]


  

