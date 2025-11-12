from django.core.management.base import BaseCommand
from gold_app.services.prediction_service import prediction_service


class Command(BaseCommand):
    help = 'Train or retrain the gold price prediction model'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Training gold price prediction model...'))
        
        try:
            metrics = prediction_service.train_model()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n✓ Model trained successfully!\n\n'
                    f'Training Metrics:\n'
                    f'  - MAE: {metrics["train_mae"]:.2f}\n'
                    f'  - RMSE: {metrics["train_rmse"]:.2f}\n'
                    f'  - R²: {metrics["train_r2"]:.4f}\n'
                    f'  - Samples: {metrics["training_samples"]}\n\n'
                    f'Test Metrics:\n'
                    f'  - MAE: {metrics["test_mae"]:.2f}\n'
                    f'  - RMSE: {metrics["test_rmse"]:.2f}\n'
                    f'  - R²: {metrics["test_r2"]:.4f}\n'
                    f'  - Samples: {metrics["test_samples"]}\n'
                )
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Error training model: {str(e)}')
            )
            raise
