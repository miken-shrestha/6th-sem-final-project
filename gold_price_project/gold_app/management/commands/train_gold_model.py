from django.core.management.base import BaseCommand
from gold_app.services.data_service import gold_data_service
from gold_app.services.prediction_service import improved_prediction_service
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Train the gold price prediction model with improved features'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=365,
            help='Number of days of historical data to use (default: 365)'
        )
    
    def handle(self, *args, **options):
        days = options['days']
        
        self.stdout.write("🚀 Starting Gold Price Model Training Process...")
        self.stdout.write("=" * 50)
        
        # Step 1: Update or create gold price data
        self.stdout.write("\n1. 📊 Setting up training data...")
        try:
            # First, let's check current data
            from gold_app.models import GoldPrice
            current_count = GoldPrice.objects.count()
            self.stdout.write(f"   Current gold price records: {current_count}")
            
            if current_count < 50:
                self.stdout.write("   ⚠️  Insufficient data. Creating realistic sample data...")
                self.create_sample_data(days)
            else:
                self.stdout.write("   ✅ Sufficient data available")
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"   ❌ Data setup failed: {e}"))
            return
        
        # Step 2: Train the model
        self.stdout.write("\n2. 🤖 Training ML model...")
        try:
            metrics = improved_prediction_service.train_model()
            
            self.stdout.write(
                self.style.SUCCESS(
                    "   ✅ Model trained successfully!\n"
                    f"   📈 Performance Metrics:\n"
                    f"      - Mean Absolute Error: ${metrics['test_mae']:.2f}\n"
                    f"      - Root Mean Squared Error: ${metrics['test_rmse']:.2f}\n"
                    f"      - R² Score: {metrics['test_r2']:.4f}\n"
                    f"      - Confidence Score: {metrics['confidence_score']:.2%}\n"
                    f"      - Training Samples: {metrics['training_samples']}\n"
                    f"      - Test Samples: {metrics['test_samples']}"
                )
            )
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"   ❌ Model training failed: {e}"))
            return
        
        # Step 3: Test the model
        self.stdout.write("\n3. 🧪 Testing model predictions...")
        try:
            prediction = improved_prediction_service.predict_next_day()
            
            self.stdout.write(
                self.style.SUCCESS(
                    "   ✅ Prediction test successful!\n"
                    f"   🔮 Sample Prediction:\n"
                    f"      - Predicted Price: ${prediction['predicted_price']:.2f}\n"
                    f"      - Target Date: {prediction['target_date'].strftime('%Y-%m-%d')}\n"
                    f"      - Confidence: {prediction['confidence_score']:.2%}\n"
                    f"      - Model Version: {prediction['model_version']}"
                )
            )
            
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"   ⚠️  Prediction test failed: {e}"))
        
        self.stdout.write("\n" + "=" * 50)
        self.stdout.write(self.style.SUCCESS("🎉 Model training process completed!"))
    
    def create_sample_data(self, days=365):
        """Create realistic sample gold price data"""
        from gold_app.models import GoldPrice
        from django.utils import timezone
        from datetime import timedelta
        import random
        
        self.stdout.write(f"   Creating {days} days of sample data...")
        
        # Realistic gold price simulation
        base_price = 1800
        current_date = timezone.now() - timedelta(days=days)
        
        prices_created = 0
        for i in range(days):
            # Realistic price movement with trends
            trend = 0.1  # Slight upward trend
            volatility = 15  # Daily price movement
            
            # Add some market cycles
            if i % 90 < 30:  # Bullish period
                trend = 0.3
            elif i % 90 < 60:  # Consolidation
                trend = 0.0
            else:  # Bearish period
                trend = -0.2
            
            price_change = trend + random.uniform(-volatility, volatility) / 100
            base_price = base_price * (1 + price_change)
            
            # Ensure realistic price range
            base_price = max(1600, min(2200, base_price))
            
            # Create the price record
            GoldPrice.objects.create(
                date=current_date,
                price=round(base_price, 2),
                source='realistic_sample'
            )
            
            current_date += timedelta(days=1)
            prices_created += 1
            
            # Progress indicator
            if prices_created % 100 == 0:
                self.stdout.write(f"   Created {prices_created} records...")
        
        self.stdout.write(f"   ✅ Created {prices_created} sample gold price records")