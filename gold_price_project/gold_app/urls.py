"""
gold_app/urls.py

URL patterns for gold price prediction app
"""
from django.urls import path
from gold_app import views

urlpatterns = [
    # Public pages
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # User dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('predictions/', views.predictions_view, name='predictions'),
    path('predictions/create/', views.create_prediction, name='create_prediction'),
    path('profile/', views.profile_view, name='profile'),
    
    # Admin pages - CHANGED URLS TO AVOID CONFLICT
    path('app-admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('app-admin/train-model/', views.train_model_view, name='train_model'),
    path('app-admin/daily-update/', views.manual_daily_update, name='manual_daily_update'),  # CHANGED
    
    # API endpoints
    path('api/price-history/', views.api_price_history, name='api_price_history'),
    path('api/predictions-chart/', views.api_predictions_chart, name='api_predictions_chart'),
    path('api/future-predictions/', views.api_future_predictions, name='api_future_predictions'),
    path('api/model-performance/', views.api_model_performance, name='api_model_performance'),
    
    # Data management
    path('mvp/', views.mvp_home, name='mvp_home'),
    path('quick-populate/', views.quick_populate_data, name='quick_populate'),
    path('delete-data/', views.delete_all_data, name='delete_data'),
]