import google.generativeai as genai
from django.conf import settings
import base64
from PIL import Image
import io

class GeminiCarAnalysisService:
    def __init__(self):
        # Проверка API ключа
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY не установлен в настройках Django")
        
        # Настройка API ключа
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def analyze_car_image(self, image_file):
        """
        Анализирует изображение автомобиля с помощью Gemini API
        """
        try:
            # Подготовка изображения
            image = Image.open(image_file)
            
            # Создание промпта для анализа
            prompt = """
            Проанализируй это изображение и определи:
            
            0. ПРОВЕРКА: Это автомобиль или другое транспортное средство?
            - Если это НЕ автомобиль (мотоцикл, велосипед, грузовик, автобус, трактор и т.д.), верни "not_car": true
            - Если это автомобиль (легковая машина), верни "not_car": false
            
            1. ЧИСТОТА: Оцени, чистый ли автомобиль или грязный
            - clean: если автомобиль чистый, без грязи, пыли, пятен
            - dirty: если автомобиль грязный, есть грязь, пыль, пятна
            
            2. СОСТОЯНИЕ: Оцени, битый ли автомобиль или нет
            - good: если нет видимых повреждений, вмятин, царапин
            - damaged: если есть видимые повреждения, вмятины, царапины, трещины
            
            3. РЕКОМЕНДАЦИИ: Предоставь детальные рекомендации по улучшению автомобиля
            
            Ответь СТРОГО в формате JSON:
            {
                "not_car": true или false,
                "cleanliness": "clean" или "dirty",
                "condition": "good" или "damaged", 
                "analysis_details": "подробное описание того, что ты видишь на фото",
                "confidence_score": число от 0 до 1 (уверенность в анализе),
                "cleaning_recommendations": "детальные рекомендации по очистке нализов, грязи, пятен с конкретными советами",
                "improvement_suggestions": "предложения по улучшению внешнего вида и состояния автомобиля",
                "maintenance_tips": "советы по уходу за автомобилем для поддержания его в отличном состоянии"
            }
            
            Будь точным и объективным в оценке. Рекомендации должны быть практичными и полезными.
            """
            
            # Отправка запроса к Gemini
            response = self.model.generate_content([prompt, image])
            
            # Парсинг ответа
            response_text = response.text.strip()
            
            # Попытка извлечь JSON из ответа
            import json
            import re
            
            # Ищем JSON в ответе
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                result = json.loads(json_str)
                
                # Проверяем, является ли объект автомобилем
                if result.get('not_car', False):
                    return {
                        'success': False,
                        'error': 'На изображении не автомобиль. Пожалуйста, загрузите фото легкового автомобиля.',
                        'cleanliness': 'unknown',
                        'condition': 'unknown',
                        'analysis_details': 'Обнаружено не автомобильное транспортное средство',
                        'confidence_score': 0.0,
                        'cleaning_recommendations': '',
                        'improvement_suggestions': '',
                        'maintenance_tips': ''
                    }
                
                return {
                    'success': True,
                    'cleanliness': result.get('cleanliness', 'unknown'),
                    'condition': result.get('condition', 'unknown'),
                    'analysis_details': result.get('analysis_details', ''),
                    'confidence_score': float(result.get('confidence_score', 0.5)),
                    'cleaning_recommendations': result.get('cleaning_recommendations', ''),
                    'improvement_suggestions': result.get('improvement_suggestions', ''),
                    'maintenance_tips': result.get('maintenance_tips', '')
                }
            else:
                # Если JSON не найден, попробуем извлечь информацию из текста
                return self._parse_text_response(response_text)
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'cleanliness': 'unknown',
                'condition': 'unknown',
                'analysis_details': f'Ошибка при анализе: {str(e)}',
                'confidence_score': 0.0,
                'cleaning_recommendations': '',
                'improvement_suggestions': '',
                'maintenance_tips': ''
            }
    
    def _parse_text_response(self, text):
        """
        Парсит текстовый ответ, если JSON не найден
        """
        cleanliness = 'unknown'
        condition = 'unknown'
        confidence_score = 0.5
        
        text_lower = text.lower()
        
        # Определение чистоты
        if 'чистый' in text_lower or 'clean' in text_lower:
            cleanliness = 'clean'
        elif 'грязный' in text_lower or 'dirty' in text_lower:
            cleanliness = 'dirty'
        
        # Определение состояния
        if 'небитый' in text_lower or 'good' in text_lower or 'повреждений нет' in text_lower:
            condition = 'good'
        elif 'битый' in text_lower or 'damaged' in text_lower or 'поврежден' in text_lower:
            condition = 'damaged'
        
        return {
            'success': True,
            'cleanliness': cleanliness,
            'condition': condition,
            'analysis_details': text,
            'confidence_score': confidence_score,
            'cleaning_recommendations': 'Рекомендации по очистке будут доступны после полного анализа',
            'improvement_suggestions': 'Предложения по улучшению будут доступны после полного анализа',
            'maintenance_tips': 'Советы по уходу будут доступны после полного анализа'
        }
