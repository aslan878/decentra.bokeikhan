from django.db import models
from django.utils import timezone

class CarAnalysis(models.Model):
    CLEANLINESS_CHOICES = [
        ('clean', 'Чистый'),
        ('dirty', 'Грязный'),
    ]
    
    CONDITION_CHOICES = [
        ('good', 'Небитый'),
        ('damaged', 'Битый'),
    ]
    
    # Основные поля
    image = models.ImageField(upload_to='car_images/', verbose_name='Фото автомобиля')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Дата анализа')
    
    # Результаты анализа
    cleanliness = models.CharField(
        max_length=10, 
        choices=CLEANLINESS_CHOICES, 
        verbose_name='Чистота'
    )
    condition = models.CharField(
        max_length=10, 
        choices=CONDITION_CHOICES, 
        verbose_name='Состояние'
    )
    
    # Дополнительная информация от Gemini
    analysis_details = models.TextField(blank=True, verbose_name='Детали анализа')
    confidence_score = models.FloatField(null=True, blank=True, verbose_name='Уверенность анализа')
    
    # Рекомендации по улучшению
    cleaning_recommendations = models.TextField(blank=True, verbose_name='Рекомендации по очистке')
    improvement_suggestions = models.TextField(blank=True, verbose_name='Предложения по улучшению')
    maintenance_tips = models.TextField(blank=True, verbose_name='Советы по уходу')
    
    class Meta:
        verbose_name = 'Анализ автомобиля'
        verbose_name_plural = 'Анализы автомобилей'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Анализ от {self.created_at.strftime('%d.%m.%Y %H:%M')} - {self.get_cleanliness_display()}, {self.get_condition_display()}"
