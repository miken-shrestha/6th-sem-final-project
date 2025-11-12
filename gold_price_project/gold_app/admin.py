"""
gold_app/admin.py

Django admin configuration for gold price prediction models
"""
from django.contrib import admin
from django.utils.html import format_html
from gold_app.models import GoldPrice, Prediction, UserProfile, ModelPerformance


@admin.register(GoldPrice)
class GoldPriceAdmin(admin.ModelAdmin):
    """Admin interface for GoldPrice model"""
    list_display = ['date', 'formatted_price', 'source', 'created_at']
    list_filter = ['source', 'date']
    search_fields = ['price', 'source']
    date_hierarchy = 'date'
    ordering = ['-date']
    
    def formatted_price(self, obj):
        """Display price with currency symbol"""
        return format_html('<strong>${}</strong>', obj.price)
    formatted_price.short_description = 'Price (USD)'
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Price Information', {
            'fields': ('date', 'price', 'source')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    """Admin interface for Prediction model"""
    list_display = [
        'user', 'prediction_date', 'target_date', 
        'formatted_predicted_price', 'formatted_actual_price',
        'accuracy_display', 'confidence_score', 'model_version'
    ]
    list_filter = ['model_version', 'prediction_date', 'user']
    search_fields = ['user__username', 'model_version']
    date_hierarchy = 'prediction_date'
    ordering = ['-prediction_date']
    
    def formatted_predicted_price(self, obj):
        """Display predicted price with currency symbol"""
        return format_html('<strong>${}</strong>', obj.predicted_price)
    formatted_predicted_price.short_description = 'Predicted Price'
    
    def formatted_actual_price(self, obj):
        """Display actual price with currency symbol"""
        if obj.actual_price:
            return format_html('<strong>${}</strong>', obj.actual_price)
        return format_html('<em style="color: gray;">Not yet available</em>')
    formatted_actual_price.short_description = 'Actual Price'
    
    def accuracy_display(self, obj):
        """Display accuracy with color coding"""
        accuracy = obj.accuracy_percentage
        if accuracy is None:
            return format_html('<em style="color: gray;">N/A</em>')
        
        if accuracy >= 90:
            color = 'green'
        elif accuracy >= 70:
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{:.2f}%</span>',
            color, accuracy
        )
    accuracy_display.short_description = 'Accuracy'
    
    readonly_fields = ['created_at', 'updated_at', 'error_margin', 'accuracy_percentage']
    
    fieldsets = (
        ('Prediction Details', {
            'fields': ('user', 'model_version', 'prediction_date', 'target_date')
        }),
        ('Prices', {
            'fields': ('predicted_price', 'actual_price', 'confidence_score')
        }),
        ('Performance Metrics', {
            'fields': ('error_margin', 'accuracy_percentage'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('user')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin interface for UserProfile model"""
    list_display = ['user', 'phone_number', 'notification_enabled', 'created_at']
    list_filter = ['notification_enabled', 'email_notifications', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone_number']
    ordering = ['-created_at']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'bio', 'phone_number')
        }),
        ('Notification Settings', {
            'fields': ('notification_enabled', 'email_notifications')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('user')


@admin.register(ModelPerformance)
class ModelPerformanceAdmin(admin.ModelAdmin):
    """Admin interface for ModelPerformance model"""
    list_display = [
        'model_version', 'evaluation_date', 
        'formatted_mae', 'formatted_rmse', 'formatted_r2',
        'training_samples'
    ]
    list_filter = ['model_version', 'evaluation_date']
    search_fields = ['model_version', 'notes']
    date_hierarchy = 'evaluation_date'
    ordering = ['-evaluation_date']
    
    def formatted_mae(self, obj):
        """Display MAE with formatting"""
        return format_html('<strong>{:.2f}</strong>', obj.mae)
    formatted_mae.short_description = 'MAE'
    
    def formatted_rmse(self, obj):
        """Display RMSE with formatting"""
        return format_html('<strong>{:.2f}</strong>', obj.rmse)
    formatted_rmse.short_description = 'RMSE'
    
    def formatted_r2(self, obj):
        """Display R² score with color coding"""
        r2 = obj.r2_score
        if r2 >= 0.8:
            color = 'green'
        elif r2 >= 0.6:
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{:.4f}</span>',
            color, r2
        )
    formatted_r2.short_description = 'R² Score'
    
    readonly_fields = ['created_at', 'updated_at', 'evaluation_date']
    
    fieldsets = (
        ('Model Information', {
            'fields': ('model_version', 'evaluation_date', 'training_samples')
        }),
        ('Performance Metrics', {
            'fields': ('mae', 'rmse', 'r2_score')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Customize admin site header and title
admin.site.site_header = "Gold Price Prediction Admin"
admin.site.site_title = "Gold Price Admin"
admin.site.index_title = "Welcome to Gold Price Prediction Administration"