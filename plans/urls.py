from django.urls import path

from plans import views

app_name = 'plans'

urlpatterns = [
    path('', views.plans_list_view, name='list'),
]
