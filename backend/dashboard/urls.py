from django.urls import path

from .views import DashboardMetricsView


app_name = 'dashboard'

urlpatterns = [
    path('metrics/', DashboardMetricsView.as_view(), name='metrics'),
]
