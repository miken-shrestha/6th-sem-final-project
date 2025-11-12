from django.core.management.base import BaseCommand
from gold_app.services.prediction_service import prediction_service


class Command(BaseCommand):
    help = 'Generate future gold price predictions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=7,
            help='Number of days to predict (default: 7)'
        )

    def handle(self, *args, **options):
        days = options['days']
        
        self.stdout.write(
            self.style.SUCCESS(f'Generating predictions for next {days} days...')
        )
        
        try:
            predictions = prediction_service.predict_future(days=days)
            
            self.stdout.write(self.style.SUCCESS('\n✓ Predictions generated!\n'))
            
            for pred in predictions:
                self.stdout.write(
                    f"Day {pred['day']} ({pred['target_date'].strftime('%Y-%m-%d')}): "
                    f"${pred['predicted_price']:.2f} "
                    f"(confidence: {pred['confidence_score']:.1%})"
                )
        
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Error generating predictions: {str(e)}')
            )
            raise