from django import forms
from django.contrib.auth.models import User
from .models import UserProfile
from PIL import Image
import os


class UserProfileForm(forms.ModelForm):
    """Форма для редактирования профиля пользователя"""
    username = forms.CharField(max_length=150, required=True, label='Имя пользователя')
    email = forms.EmailField(required=False, label='Email')
    first_name = forms.CharField(max_length=30, required=False, label='Имя')
    last_name = forms.CharField(max_length=30, required=False, label='Фамилия')

    class Meta:
        model = UserProfile
        fields = ['avatar']
        labels = {
            'avatar': 'Аватар',
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if self.user:
            self.fields['username'].initial = self.user.username
            self.fields['email'].initial = self.user.email
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if self.user and User.objects.exclude(pk=self.user.pk).filter(username=username).exists():
            raise forms.ValidationError('Пользователь с таким именем уже существует.')
        return username

    def save(self, commit=True):
        profile = super().save(commit=False)

        # Обновляем данные пользователя
        if self.user:
            self.user.username = self.cleaned_data['username']
            self.user.email = self.cleaned_data['email']
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']

            # Обработка аватара
            if 'avatar' in self.changed_data and self.cleaned_data.get('avatar'):
                avatar = self.cleaned_data['avatar']
                # Обрезаем и изменяем размер аватара
                try:
                    img = Image.open(avatar)
                    # Конвертируем в RGB если нужно
                    if img.mode != 'RGB':
                        img = img.convert('RGB')

                    # Обрезаем до квадрата (берем меньшую сторону)
                    width, height = img.size
                    size = min(width, height)
                    left = (width - size) // 2
                    top = (height - size) // 2
                    img = img.crop((left, top, left + size, top + size))

                    # Изменяем размер до 200x200
                    img = img.resize((200, 200), Image.Resampling.LANCZOS)

                    # Сохраняем обратно в файл
                    from io import BytesIO
                    from django.core.files.uploadedfile import InMemoryUploadedFile
                    import sys

                    output = BytesIO()
                    img.save(output, format='JPEG', quality=85)
                    output.seek(0)

                    # Удаляем старый аватар если есть
                    if profile.avatar:
                        old_path = profile.avatar.path
                        if os.path.exists(old_path):
                            os.remove(old_path)

                    # Создаем новый файл
                    profile.avatar = InMemoryUploadedFile(
                        output, 'ImageField', f"{self.user.username}_avatar.jpg",
                        'image/jpeg', sys.getsizeof(output), None
                    )
                except Exception as e:
                    # Если ошибка обработки изображения, просто сохраняем как есть
                    pass

            if commit:
                self.user.save()
                profile.save()

        return profile
