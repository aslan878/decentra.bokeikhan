from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import CarAnalysis
from .gemini_service import GeminiCarAnalysisService
from .forms import CarImageForm

def home(request):
    """Главная страница с формой загрузки"""
    if request.method == 'POST':
        form = CarImageForm(request.POST, request.FILES)
        if form.is_valid():
            # Сохраняем изображение
            car_analysis = form.save(commit=False)
            
            # Анализируем изображение с помощью Gemini
            gemini_service = GeminiCarAnalysisService()
            analysis_result = gemini_service.analyze_car_image(car_analysis.image)
            
            if analysis_result['success']:
                # Сохраняем результаты анализа
                car_analysis.cleanliness = analysis_result['cleanliness']
                car_analysis.condition = analysis_result['condition']
                car_analysis.analysis_details = analysis_result['analysis_details']
                car_analysis.confidence_score = analysis_result['confidence_score']
                car_analysis.cleaning_recommendations = analysis_result['cleaning_recommendations']
                car_analysis.improvement_suggestions = analysis_result['improvement_suggestions']
                car_analysis.maintenance_tips = analysis_result['maintenance_tips']
                car_analysis.save()
                
                messages.success(request, 'Анализ автомобиля завершен успешно!')
                return redirect('car_analysis:result', analysis_id=car_analysis.id)
            else:
                messages.error(request, f'Ошибка при анализе: {analysis_result.get("error", "Неизвестная ошибка")}')
    else:
        form = CarImageForm()
    
    # Получаем последние анализы для отображения
    recent_analyses = CarAnalysis.objects.all()[:5]
    
    return render(request, 'car_analysis/home.html', {
        'form': form,
        'recent_analyses': recent_analyses
    })

def analysis_result(request, analysis_id):
    """Страница с результатами анализа"""
    try:
        analysis = CarAnalysis.objects.get(id=analysis_id)
        return render(request, 'car_analysis/result.html', {'analysis': analysis})
    except CarAnalysis.DoesNotExist:
        messages.error(request, 'Анализ не найден')
        return redirect('car_analysis:home')

def analysis_list(request):
    """Список всех анализов"""
    analyses = CarAnalysis.objects.all()
    return render(request, 'car_analysis/list.html', {'analyses': analyses})

def api_analyze(request):
    """API endpoint для анализа (для AJAX запросов)"""
    if request.method == 'POST' and request.FILES.get('image'):
        form = CarImageForm(request.POST, request.FILES)
        if form.is_valid():
            car_analysis = form.save(commit=False)
            
            # Анализируем изображение
            gemini_service = GeminiCarAnalysisService()
            analysis_result = gemini_service.analyze_car_image(car_analysis.image)
            
            if analysis_result['success']:
                car_analysis.cleanliness = analysis_result['cleanliness']
                car_analysis.condition = analysis_result['condition']
                car_analysis.analysis_details = analysis_result['analysis_details']
                car_analysis.confidence_score = analysis_result['confidence_score']
                car_analysis.cleaning_recommendations = analysis_result['cleaning_recommendations']
                car_analysis.improvement_suggestions = analysis_result['improvement_suggestions']
                car_analysis.maintenance_tips = analysis_result['maintenance_tips']
                car_analysis.save()
                
                return JsonResponse({
                    'success': True,
                    'analysis_id': car_analysis.id,
                    'cleanliness': car_analysis.get_cleanliness_display(),
                    'condition': car_analysis.get_condition_display(),
                    'analysis_details': car_analysis.analysis_details,
                    'confidence_score': car_analysis.confidence_score
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': analysis_result.get('error', 'Ошибка анализа')
                })
    
    return JsonResponse({'success': False, 'error': 'Неверные данные'})

def clear_all_analyses(request):
    """Очистка всех анализов"""
    if request.method == 'POST':
        try:
            # Удаляем все анализы
            count = CarAnalysis.objects.count()
            CarAnalysis.objects.all().delete()
            messages.success(request, f'Успешно удалено {count} анализов.')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении: {str(e)}')
    
    return redirect('car_analysis:home')
