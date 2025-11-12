import random
from datetime import datetime, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from gold_app.models import GoldPrice
from gold_app.services.prediction_service import prediction_service


class Command(BaseCommand):
    help = 'Populate initial gold price data and train the ML model'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=365,
            help='Number of days of historical data to generate (default: 365)'
        )
        parser.add_argument(
            '--train',
            action='store_true',
            help='Train the ML model after populating data'
        )

    def handle(self, *args, **options):
        days = options['days']
        should_train = options['train']
        
        self.stdout.write(self.style.SUCCESS(f'Generating {days} days of gold price data...'))
        
        # Check if data already exists
        existing_count = GoldPrice.objects.count()
        if existing_count > 0:
            self.stdout.write(
                self.style.WARNING(
                    f'Database already contains {existing_count} price records. '
                    'This command will only add new dates.'
                )
            )
        
        # Generate realistic gold price data
        self.generate_gold_prices(days)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'✓ Data population complete! Total records: {GoldPrice.objects.count()}'
            )
        )
        
        # Train model if requested
        if should_train:
            self.stdout.write(self.style.SUCCESS('\nTraining ML model...'))
            try:
                metrics = prediction_service.train_model()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Model trained successfully!\n'
                        f'  - Test MAE: {metrics["test_mae"]:.2f}\n'
                        f'  - Test RMSE: {metrics["test_rmse"]:.2f}\n'
                        f'  - Test R²: {metrics["test_r2"]:.4f}\n'
                        f'  - Training samples: {metrics["training_samples"]}\n'
                        f'  - Test samples: {metrics["test_samples"]}'
                    )
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Error training model: {str(e)}')
                )
        else:
            self.stdout.write(
                self.style.WARNING(
                    '\nTo train the ML model, run: python manage.py setup_initial_data --train'
                )
            )

    def generate_gold_prices(self, days):
        """Generate realistic gold price data using random walk with trend"""
        # Starting parameters (realistic gold price around $2000)
        base_price = 2000.0
        current_price = base_price
        volatility = 20.0  # Daily volatility
        trend = 0.05  # Slight upward trend
        
        # Get the latest date in database or start from today
        latest_price = GoldPrice.objects.order_by('-date').first()
        if latest_price:
            start_date = latest_price.date + timedelta(days=1)
        else:
            start_date = timezone.now() - timedelta(days=days)
        
        prices_to_create = []
        
        for i in range(days):
            current_date = start_date + timedelta(days=i)
            
            # Skip if this date already exists
            if GoldPrice.objects.filter(date__date=current_date.date()).exists():
                continue
            
            # Random walk with trend and mean reversion
            change = random.gauss(0, volatility)
            mean_reversion = (base_price - current_price) * 0.01
            current_price += change + trend + mean_reversion
            
            # Add some occasional jumps (market events)
            if random.random() < 0.05:  # 5% chance of a jump
                jump = random.gauss(0, volatility * 3)
                current_price += jump
            
            # Ensure price stays positive and within reasonable bounds
            current_price = max(1500, min(3000, current_price))
            
            prices_to_create.append(
                GoldPrice(
                    date=current_date,
                    price=Decimal(str(round(current_price, 2))),
                    source='generated'
                )
            )
        
        # Bulk create for efficiency
        if prices_to_create:
            GoldPrice.objects.bulk_create(prices_to_create, batch_size=100)
            self.stdout.write(
                self.style.SUCCESS(f'  Created {len(prices_to_create)} new price records')
            )
        else:
            self.stdout.write(
                self.style.WARNING('  No new records to create (all dates already exist)')
            )
