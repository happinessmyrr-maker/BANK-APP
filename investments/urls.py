from django.urls import path

from investments import views

app_name = 'investments'

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('calculator/', views.calculator_view, name='calculator'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('plans/create/', views.create_plan_view, name='create_plan'),
    path('investments/fund/', views.fund_investment_view, name='fund'),
    path('investments/withdraw/', views.withdraw_investment_view, name='withdraw'),
    path('history/', views.history_view, name='history'),
]
