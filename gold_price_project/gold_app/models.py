"""
Gold App Models
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Abstract base model with timestamp fields"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
    
class GoldPriceManager(models.Manager):
    """Custom manager for GoldPrice model"""
    
    def get_latest_price(self):
        """Get the most recent gold price"""
        return self.order_by('-date').first()
    
    def get_price_range(self, start_date, end_date):
        """Get prices within a date range"""
        return self.filter(date__range=[start_date, end_date]).order_by('date')
    
    def get_average_price(self, days=30):
        """Get average price for last N days"""
        cutoff_date = timezone.now() - timezone.timedelta(days=days)
        return self.filter(date__gte=cutoff_date).aggregate(
            avg_price=models.Avg('price')
        )['avg_price']

class GoldPrice(TimeStampedModel):
    """Stores historical and current gold prices"""
    # CHANGE: Use DateField instead of DateTimeField to avoid timezone warnings
    date = models.DateField(unique=True, db_index=True)  # CHANGED FROM DateTimeField
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Gold price in NPR per tola"
    )
    usd_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Gold price in USD per ounce"
    )
    price_per_tola = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Gold price in NPR per tola (explicit)"
    )
    price_per_ounce_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Gold price in USD per ounce (explicit)"
    )
    source = models.CharField(
        max_length=50,
        default='manual',
        help_text="Source of the price data (API name or 'manual')"
    )
    
    objects = GoldPriceManager()
    
    class Meta:
        ordering = ['-date']
        verbose_name = 'Gold Price'
        verbose_name_plural = 'Gold Prices'
        indexes = [
            models.Index(fields=['-date']),
        ]
    
    def __str__(self):
        return f"रु {self.price:,.2f}/tola on {self.date.strftime('%Y-%m-%d')}"
    
    def get_price_per_gram(self):
        """Get price per gram (1 tola = 11.66 grams)"""
        return float(self.price) / 11.66
    
    def get_price_per_bhori(self):
        """Get price per bhori (same as tola in Nepal)"""
        return float(self.price)



class PredictionManager(models.Manager):
    """Custom manager for Prediction model"""
    
    def get_user_predictions(self, user):
        """Get all predictions for a specific user"""
        return self.filter(user=user).order_by('-prediction_date')
    
    def get_recent_predictions(self, days=7):
        """Get predictions from last N days"""
        cutoff_date = timezone.now() - timezone.timedelta(days=days)
        return self.filter(prediction_date__gte=cutoff_date).order_by('-prediction_date')
    
    def get_accuracy_metrics(self):
        """Calculate prediction accuracy metrics"""
        predictions = self.exclude(actual_price__isnull=True)
        if not predictions.exists():
            return None
        
        errors = []
        for pred in predictions:
            error = abs(float(pred.predicted_price) - float(pred.actual_price))
            errors.append(error)
        
        mae = sum(errors) / len(errors)  # Mean Absolute Error
        return {
            'mae': mae,
            'count': len(errors)
        }


class Prediction(TimeStampedModel):
    """Stores gold price predictions"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='predictions'
    )
    # CHANGE: Use DateField instead of DateTimeField where only date is needed
    prediction_date = models.DateField(  # CHANGED FROM DateTimeField
        db_index=True,
        help_text="Date when prediction was made"
    )
    target_date = models.DateField(  # CHANGED FROM DateTimeField
        help_text="Date for which price is predicted"
    )
    predicted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Predicted gold price in USD per ounce"
    )
    actual_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Actual price (filled after target date)"
    )
    confidence_score = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0)],
        help_text="ML model confidence score (0-1)"
    )
    model_version = models.CharField(
        max_length=50,
        default='v1.0',
        help_text="Version of ML model used"
    )
    
    objects = PredictionManager()
    
    class Meta:
        ordering = ['-prediction_date']
        verbose_name = 'Price Prediction'
        verbose_name_plural = 'Price Predictions'
        indexes = [
            models.Index(fields=['-prediction_date']),
            models.Index(fields=['user', '-prediction_date']),
            models.Index(fields=['target_date']),
        ]
    
    def __str__(self):
        return f"Prediction by {self.user.username}: ${self.predicted_price} for {self.target_date.strftime('%Y-%m-%d')}"
    
    @property
    def error_margin(self):
        """Calculate prediction error if actual price is available"""
        if self.actual_price:
            return abs(float(self.predicted_price) - float(self.actual_price))
        return None
    
    @property
    def accuracy_percentage(self):
        """Calculate prediction accuracy as percentage"""
        if self.actual_price and float(self.actual_price) > 0:
            error = abs(float(self.predicted_price) - float(self.actual_price))
            accuracy = (1 - (error / float(self.actual_price))) * 100
            return max(0, min(100, accuracy))  # Clamp between 0-100
        return None
    
    def clean(self):
        """Validate the model"""
        from django.core.exceptions import ValidationError
        if self.target_date <= self.prediction_date:
            raise ValidationError({
                'target_date': 'Target date must be after prediction date'
            })


class UserProfile(TimeStampedModel):
    """Extended user profile for additional user data"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    bio = models.TextField(max_length=500, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    notification_enabled = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"Profile of {self.user.username}"


class ModelPerformance(TimeStampedModel):
    """Track ML model performance metrics over time"""
    model_version = models.CharField(max_length=50, db_index=True)
    evaluation_date = models.DateTimeField(auto_now_add=True)
    mae = models.FloatField(help_text="Mean Absolute Error")
    rmse = models.FloatField(help_text="Root Mean Squared Error")
    r2_score = models.FloatField(help_text="R² Score")
    training_samples = models.IntegerField(help_text="Number of training samples used")
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-evaluation_date']
        verbose_name = 'Model Performance'
        verbose_name_plural = 'Model Performance Records'
    
    def __str__(self):
        return f"{self.model_version} - MAE: {self.mae:.2f} ({self.evaluation_date.strftime('%Y-%m-%d')})"