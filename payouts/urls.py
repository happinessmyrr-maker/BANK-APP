from django.urls import path

from payouts import views

app_name = 'payouts'

urlpatterns = [
    path('', views.admin_operations_view, name='manage'),
    path('payouts/', views.admin_operations_view, name='payouts'),
]
