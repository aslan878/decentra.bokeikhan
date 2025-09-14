from django.contrib import admin
from .models import CarAnalysis

@admin.register(CarAnalysis)
class CarAnalysisAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'cleanliness', 'condition']
    list_filter = ['cleanliness', 'condition', 'created_at']
    search_fields = ['analysis_details']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('image', 'created_at')
        }),
        ('Результаты анализа', {
            'fields': ('cleanliness', 'condition')
        }),
        ('Детали', {
            'fields': ('analysis_details',),
            'classes': ('collapse',)
        }),
    )
