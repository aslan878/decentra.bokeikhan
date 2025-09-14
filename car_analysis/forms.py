from django import forms
from .models import CarAnalysis

class CarImageForm(forms.ModelForm):
    class Meta:
        model = CarAnalysis
        fields = ['image']
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'id': 'car-image-input'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].label = 'Выберите фото автомобиля'
        self.fields['image'].help_text = 'Поддерживаются форматы: JPG, PNG, GIF. Максимальный размер: 10MB'
    
    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # Проверка размера файла (10MB)
            if image.size > 10 * 1024 * 1024:
                raise forms.ValidationError('Размер файла не должен превышать 10MB')
            
            # Проверка формата
            allowed_formats = ['JPEG', 'PNG', 'GIF', 'WEBP']
            if hasattr(image, 'image') and image.image.format not in allowed_formats:
                raise forms.ValidationError('Неподдерживаемый формат изображения')
        
        return image
