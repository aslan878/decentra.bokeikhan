from django.urls import path
from . import views

app_name = 'car_analysis'

urlpatterns = [
    path('', views.home, name='home'),
    path('result/<int:analysis_id>/', views.analysis_result, name='result'),
    path('list/', views.analysis_list, name='list'),
    path('api/analyze/', views.api_analyze, name='api_analyze'),
    path('clear/', views.clear_all_analyses, name='clear'),
]
