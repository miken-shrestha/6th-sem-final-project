from django.core.management.base import BaseCommand
from django.utils import timezone
from gold_app.services.price_updater import daily_updater
from gold_app.models import GoldPrice
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Automatically update daily gold prices and prediction accuracy'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--simulate',
            action='store_true',
            help='Simulate the update without saving to database',
        )
    
    def handle(self, *args, **options):
        simulate = options['simulate']
        
        self.stdout.write(
            self.style.SUCCESS('🔄 Starting Automatic Gold Price Update')
        )
        
        if simulate:
            self.stdout.write(
                self.style.WARNING('🔶 SIMULATION MODE - No changes will be saved')
            )
            return
        
        try:
            # Check if today's price already exists
            today = timezone.now().date()
            existing_price = GoldPrice.objects.filter(date=today).first()
            
            if existing_price:
                self.stdout.write(
                    self.style.WARNING(f'📊 Price for {today} already exists: रु {existing_price.price:,.2f}')
                )
            else:
                # Run the daily update
                result = daily_updater.run_daily_update()
                
                if result['success']:
                    self.stdout.write(
                        self.style.SUCCESS('✅ Daily update completed successfully!')
                    )
                    
                    if result['new_price']:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'💰 New Price: रु {result["new_price"].price:,.2f}'
                            )
                        )
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'📊 Predictions Updated: {result["predictions_updated"]}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.ERROR('❌ Daily update failed!')
                    )
            
            self.stdout.write(
                self.style.SUCCESS('🏁 Update Process Completed')
            )
            
        except Exception as e:
            logger.error(f"Daily update command failed: {e}")
            self.stdout.write(
                self.style.ERROR(f'❌ Update failed: {e}')
            )
            # Provide helpful error message
            self.stdout.write(
                self.style.WARNING('💡 Tip: Make sure your Django server dependencies are installed properly')
            )