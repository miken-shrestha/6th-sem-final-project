from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import requests
from gold_app.models import GoldPrice, Prediction
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Daily gold price update with REAL GoldAPI.io data only'
    
    def get_goldapi_price(self):
        """Get REAL gold price from GoldAPI.io"""
        try:
            # Your GoldAPI.io key
            api_key = "goldapi-fu8usmhpz8yoa-io"
            
            url = "https://www.goldapi.io/api/XAU/USD"
            headers = {
                "x-access-token": api_key,
                "Content-Type": "application/json"
            }
            
            self.stdout.write('📡 Fetching real gold price from GoldAPI.io...')
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # GoldAPI.io response format
                gold_price_usd = data['price']  # Price per ounce in USD
                
                # Convert to NPR per tola
                # 1 ounce = 31.1035 grams, 1 tola = 11.66 grams
                # USD to NPR conversion rate (current: 141)
                usd_to_npr = 141.0
                npr_per_tola = (gold_price_usd / 31.1035) * 11.66 * usd_to_npr
                
                self.stdout.write(self.style.SUCCESS(
                    f'💰 GoldAPI.io: ${gold_price_usd:,.2f}/oz'
                ))
                self.stdout.write(self.style.SUCCESS(
                    f'🇳🇵 Nepal Rate: रु {npr_per_tola:,.2f}/tola'
                ))
                
                return {
                    'price': round(npr_per_tola, 2),
                    'usd_per_ounce': gold_price_usd,
                    'source': 'goldapi_live'
                }
                
            else:
                self.stdout.write(self.style.ERROR(f'❌ GoldAPI.io Error {response.status_code}'))
                if response.status_code == 401:
                    self.stdout.write(self.style.ERROR('❌ Invalid API key - please check your GoldAPI.io key'))
                return None
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ GoldAPI.io connection failed: {str(e)}'))
            return None
    
    def update_prediction_accuracy(self, today):
        """Update accuracy for past predictions"""
        updated_count = 0
        past_predictions = Prediction.objects.filter(
            target_date__lt=today,
            actual_price__isnull=True
        )
        
        for prediction in past_predictions:
            actual_price_obj = GoldPrice.objects.filter(date=prediction.target_date).first()
            if actual_price_obj:
                prediction.actual_price = actual_price_obj.price
                
                # Calculate accuracy percentage
                if prediction.actual_price and prediction.predicted_price:
                    actual = float(prediction.actual_price)
                    predicted = float(prediction.predicted_price)
                    error = abs(actual - predicted)
                    
                    if actual > 0:
                        accuracy_percentage = max(0, 100 - (error / actual * 100))
                        prediction.accuracy_percentage = round(accuracy_percentage, 1)
                
                prediction.save()
                updated_count += 1
                logger.info(f'Updated prediction {prediction.id}: Accuracy {prediction.accuracy_percentage}%')
        
        return updated_count
    
    def handle(self, *args, **options):
        self.stdout.write('🔄 Starting Daily Gold Price Update (Real Data Only)...')
        
        try:
            today = timezone.now().date()
            
            # Check if today's price exists
            existing_price = GoldPrice.objects.filter(date=today).first()
            if existing_price:
                self.stdout.write(f'✅ Today\'s price already exists: रु {existing_price.price:,.2f}')
                
                # Still update prediction accuracy
                updated_count = self.update_prediction_accuracy(today)
                if updated_count > 0:
                    self.stdout.write(self.style.SUCCESS(f'📊 Updated accuracy for {updated_count} predictions'))
                return
            
            # Get REAL price from GoldAPI.io
            real_price_data = self.get_goldapi_price()
            
            if not real_price_data:
                self.stdout.write(self.style.ERROR('❌ Cannot proceed - GoldAPI.io unavailable'))
                self.stdout.write('💡 Please check your API key and internet connection')
                return
            
            # Use REAL GoldAPI.io data
            new_price = real_price_data['price']
            
            # Create new price record with REAL data
            gold_price = GoldPrice.objects.create(
                date=today,
                price=new_price,
                price_per_tola=new_price,
                price_per_ounce_usd=new_price / 141.0,
                usd_price=new_price / 141.0,
                source='goldapi_live'
            )
            
            self.stdout.write(self.style.SUCCESS('✅ REAL GOLDAPI.IO DATA'))
            self.stdout.write(self.style.SUCCESS(f'💰 Created price for {today}: रु {new_price:,.2f}'))
            self.stdout.write(f'   International: ${real_price_data["usd_per_ounce"]:,.2f}/oz')
            self.stdout.write(f'   Exchange Rate: USD 1 = NPR 141')
            self.stdout.write(f'   Source: GoldAPI.io')
            
            # Update prediction accuracy
            updated_count = self.update_prediction_accuracy(today)
            if updated_count > 0:
                self.stdout.write(self.style.SUCCESS(f'📊 Updated accuracy for {updated_count} predictions'))
            else:
                self.stdout.write('📊 No predictions needed accuracy updates')
            
            self.stdout.write(self.style.SUCCESS('🎉 Daily update completed with REAL data!'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Critical Error: {e}'))
            logger.error(f"Daily update failed: {e}")