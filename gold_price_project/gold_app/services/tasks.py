"""
Scheduled tasks for automatic updates
"""
from django_q.models import Schedule
from django_q.tasks import schedule
from gold_app.services.price_updater import price_updater
from datetime import time

def schedule_daily_updates():
    """Schedule daily price updates"""
    # Schedule price update at 9 AM daily
    schedule('gold_app.tasks.update_daily_prices',
             schedule_type=Schedule.DAILY,
             repeats=-1,  # Repeat forever
             next_run=time(9, 0))
    
    # Schedule accuracy updates at 6 PM daily
    schedule('gold_app.tasks.update_prediction_accuracy',
             schedule_type=Schedule.DAILY,
             repeats=-1,
             next_run=time(18, 0))

def update_daily_prices():
    """Task to update daily prices"""
    return price_updater.update_todays_price()

def update_prediction_accuracy():
    """Task to update prediction accuracy"""
    return price_updater.update_prediction_accuracy()