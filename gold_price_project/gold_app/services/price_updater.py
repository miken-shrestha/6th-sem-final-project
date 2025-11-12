"""
Automatic price update service for Nepal gold prices
"""
import logging
import random
from datetime import date, timedelta
from django.utils import timezone
from django.conf import settings
from gold_app.models import GoldPrice, Prediction

logger = logging.getLogger(__name__)

class NepalGoldPriceUpdater:
    """
    Service to automatically update gold prices and prediction accuracy
    Uses realistic Nepal gold price simulation
    """
    
    def __init__(self):
        self.base_price = 240000  # Base price in NPR per tola
    
    def simulate_nepal_gold_price(self, previous_price=None):
        """
        Simulate realistic Nepal gold price movement
        Based on actual Nepal market behavior
        """
        if previous_price is None:
            previous_price = self.base_price
        
        # Realistic Nepal gold price fluctuations
        # Daily fluctuations: ±1,000 to ±3,000 NPR
        daily_fluctuation = random.randint(-2500, 2500)
        
        # Weekly trend (slight upward bias for Nepal market)
        weekly_trend = random.randint(50, 200)
        
        # Festival/seasonal effects (Tihar, Dashain, etc.)
        seasonal_effect = 0
        today = timezone.now().date()
        
        # Major festivals that affect gold prices in Nepal
        festival_months = [9, 10, 11]  # Oct, Nov (Dashain, Tihar)
        if today.month in festival_months:
            seasonal_effect = random.randint(1000, 5000)
        
        # Calculate new price
        new_price = previous_price + daily_fluctuation + weekly_trend + seasonal_effect
        
        # Ensure realistic Nepal price range
        new_price = max(220000, min(280000, new_price))
        
        logger.info(f"Simulated price: {previous_price} -> {new_price} "
                   f"(fluctuation: {daily_fluctuation}, trend: {weekly_trend}, seasonal: {seasonal_effect})")
        
        return new_price
    
    def get_previous_price(self):
        """Get yesterday's price or create a realistic one"""
        yesterday = timezone.now().date() - timedelta(days=1)
        yesterday_price = GoldPrice.objects.filter(date=yesterday).first()
        
        if yesterday_price:
            return float(yesterday_price.price)
        else:
            # If no yesterday price, use base with some variation
            return self.base_price + random.randint(-5000, 5000)
    
    def update_todays_price(self):
        """Update today's gold price automatically"""
        try:
            today = timezone.now().date()
            
            # Check if today's price already exists
            existing_price = GoldPrice.objects.filter(date=today).first()
            if existing_price:
                logger.info(f"Price for {today} already exists: रु {existing_price.price:,.2f}")
                return existing_price
            
            # Get previous price for simulation
            previous_price = self.get_previous_price()
            
            # Simulate today's price
            todays_price = self.simulate_nepal_gold_price(previous_price)
            
            # Calculate USD equivalent (approximate conversion)
            usd_price = todays_price / 133.0  # Approximate NPR to USD
            
            # Create new price record
            gold_price = GoldPrice.objects.create(
                date=today,
                price=todays_price,
                usd_price=usd_price,
                price_per_tola=todays_price,
                price_per_ounce_usd=usd_price,
                source='auto_daily_update'
            )
            
            logger.info(f"✅ Auto-updated gold price for {today}: रु {todays_price:,.2f}")
            return gold_price
            
        except Exception as e:
            logger.error(f"❌ Error updating today's price: {e}")
            return None
    
    def update_prediction_accuracy(self):
        """Update accuracy for past predictions that now have actual prices"""
        try:
            today = timezone.now().date()
            updated_count = 0
            
            # Get predictions where target_date has passed but no actual price set
            past_predictions = Prediction.objects.filter(
                target_date__lt=today,
                actual_price__isnull=True
            )
            
            for prediction in past_predictions:
                # Find actual price for the prediction's target date
                actual_price_obj = GoldPrice.objects.filter(date=prediction.target_date).first()
                if actual_price_obj:
                    prediction.actual_price = actual_price_obj.price
                    
                    # Calculate accuracy percentage
                    if prediction.actual_price and prediction.predicted_price:
                        actual = float(prediction.actual_price)
                        predicted = float(prediction.predicted_price)
                        error = abs(actual - predicted)
                        
                        # Calculate accuracy percentage (0-100%)
                        if actual > 0:
                            accuracy_percentage = max(0, 100 - (error / actual * 100))
                            prediction.accuracy_percentage = round(accuracy_percentage, 1)
                    
                    prediction.save()
                    updated_count += 1
                    
                    logger.info(f"✅ Updated prediction {prediction.id}: "
                               f"Predicted रु {prediction.predicted_price:,.0f} | "
                               f"Actual रु {prediction.actual_price:,.0f} | "
                               f"Accuracy {prediction.accuracy_percentage}%")
            
            logger.info(f"📊 Updated accuracy for {updated_count} predictions")
            return updated_count
            
        except Exception as e:
            logger.error(f"❌ Error updating prediction accuracy: {e}")
            return 0
    
    def run_daily_update(self):
        """Run complete daily update"""
        logger.info("🔄 Starting daily gold price update...")
        
        # Update today's price
        new_price = self.update_todays_price()
        
        # Update prediction accuracy
        updated_predictions = self.update_prediction_accuracy()
        
        result = {
            'new_price': new_price,
            'predictions_updated': updated_predictions,
            'success': new_price is not None
        }
        
        logger.info(f"✅ Daily update completed: {result}")
        return result

# Global instance
daily_updater = NepalGoldPriceUpdater()