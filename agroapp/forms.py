from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.validators import RegexValidator
from .models import User, Announcement, Category, Rating, Image


class UserRegistrationForm(UserCreationForm):
    """Форма регистрации пользователя"""
    phone_regex = RegexValidator(
        regex=r'^\+?998?\d{9}$',
        message="Telefon raqami to'g'ri formatda kiriting. Masalan: +998901234567"
    )
    
    phone_number = forms.CharField(
        validators=[phone_regex],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+998901234567'
        }),
        label="Telefon raqami"
    )
    
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ismingizni kiriting'
        }),
        label="Ism"
    )
    
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Familiyangizni kiriting'
        }),
        label="Familiya"
    )
    
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email (ixtiyoriy)'
        }),
        label="Email"
    )
    
    user_type = forms.ChoiceField(
        choices=User.USER_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Foydalanuvchi turi"
    )
    
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }),
        label="Profil rasmi (ixtiyoriy)"
    )
    
    # Location fields
    region_id = forms.IntegerField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'region-select'
        }),
        label="Viloyat"
    )
    
    district_id = forms.IntegerField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'district-select'
        }),
        label="Tuman"
    )
    
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parol'
        }),
        label="Parol"
    )
    
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni takrorlang'
        }),
        label="Parolni takrorlang"
    )
    
    class Meta:
        model = User
        fields = ('phone_number', 'first_name', 'last_name', 'email', 'user_type', 'profile_image', 'region_id', 'district_id', 'password1', 'password2')
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if User.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError("Bu telefon raqami allaqachon ro'yxatdan o'tgan.")
        return phone_number
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['phone_number']  # Используем телефон как username
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """Форма входа пользователя"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Telefon raqami'
        }),
        label="Telefon raqami"
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parol'
        }),
        label="Parol"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = "Telefon raqami"


class UserProfileForm(forms.ModelForm):
    """Форма редактирования профиля пользователя"""
    phone_regex = RegexValidator(
        regex=r'^\+?998?\d{9}$',
        message="Telefon raqami to'g'ri formatda kiriting. Masalan: +998901234567"
    )
    
    phone_number = forms.CharField(
        validators=[phone_regex],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+998901234567'
        }),
        label="Telefon raqami"
    )
    
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ismingizni kiriting'
        }),
        label="Ism"
    )
    
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Familiyangizni kiriting'
        }),
        label="Familiya"
    )
    
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email (ixtiyoriy)'
        }),
        label="Email"
    )
    
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }),
        label="Profil rasmi (ixtiyoriy)"
    )
    
    # Location fields
    region_id = forms.IntegerField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'region-select'
        }),
        label="Viloyat"
    )
    
    district_id = forms.IntegerField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'district-select'
        }),
        label="Tuman"
    )
    
    class Meta:
        model = User
        fields = ('phone_number', 'first_name', 'last_name', 'email', 'profile_image', 'region_id', 'district_id')
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if User.objects.filter(phone_number=phone_number).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Bu telefon raqami boshqa foydalanuvchi tomonidan ishlatilgan.")
        return phone_number


class AnnouncementForm(forms.ModelForm):
    """Форма создания/редактирования объявления"""
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'E\'lon sarlavhasi'
        }),
        label="Sarlavha"
    )
    
    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Mahsulot haqida batafsil ma\'lumot'
        }),
        label="Tavsif"
    )
    
    price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00'
        }),
        label="Narxi"
    )
    
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Miqdori'
        }),
        label="Miqdori"
    )
    
    unit = forms.ChoiceField(
        choices=[
            ('', 'Birlikni tanlang'),
            ('kg', 'Kilogramm (kg)'),
            ('dona', 'Dona'),
            ('litr', 'Litr'),
            ('tonna', 'Tonna'),
            ('metr', 'Metr'),
            ('santimetr', 'Santimetr'),
            ('detsilitr', 'Detsilitr'),
            ('gramm', 'Gramm'),
            ('millilitr', 'Millilitr'),
            ('paket', 'Paket'),
            ('quti', 'Quti'),
            ('shtuk', 'Shtuk'),
            ('metr_kvadrat', 'Metr kvadrat'),
            ('metr_kub', 'Metr kub'),
            ('boshqa', 'Boshqa')
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        label="Birlik"
    )
    
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Kategoriya"
    )
    
    location = forms.ChoiceField(
        choices=[('', 'Manzilni tanlang')],
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'location-select'
        }),
        label="Manzil"
    )
    
    contact_phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly',
            'placeholder': 'Aloqa telefon raqami'
        }),
        label="Aloqa telefon raqami"
    )
    
    class Meta:
        model = Announcement
        fields = ('title', 'description', 'price', 'quantity', 'unit', 'category', 'location', 'contact_phone')


class RatingForm(forms.ModelForm):
    """Форма оценки"""
    rating = forms.IntegerField(
        min_value=1,
        max_value=5,
        widget=forms.Select(
            choices=[(i, f"{i} yulduz") for i in range(1, 6)],
            attrs={'class': 'form-control'}
        ),
        label="Baho"
    )
    
    comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Izohingiz (ixtiyoriy)'
        }),
        label="Izoh"
    )
    
    class Meta:
        model = Rating
        fields = ('rating', 'comment')


class ImageUploadForm(forms.ModelForm):
    """Форма загрузки изображений"""
    image = forms.ImageField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }),
        label="Rasm"
    )
    
    caption = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Rasm sarlavhasi (ixtiyoriy)'
        }),
        label="Sarlavha"
    )
    
    is_primary = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Asosiy rasm"
    )
    
    class Meta:
        model = Image
        fields = ('image', 'caption', 'is_primary')


class SearchForm(forms.Form):
    """Форма поиска"""
    user_type = forms.ChoiceField(
        choices=[('', 'Barcha foydalanuvchilar')] + User.USER_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Foydalanuvchi turi"
    )
    
    query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Qidirish...'
        }),
        label="Qidirish"
    )
    
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="Barcha kategoriyalar",
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Kategoriya"
    )
    
    region_id = forms.ChoiceField(
        choices=[('', 'Barcha viloyatlar')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Viloyat"
    )
    
    min_price = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min narx'
        }),
        label="Min narx"
    )
    
    max_price = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max narx'
        }),
        label="Max narx"
    )


class PasswordChangeForm(forms.Form):
    """Форма смены пароля"""
    current_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Joriy parol'
        }),
        label="Joriy parol"
    )
    
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Yangi parol'
        }),
        label="Yangi parol"
    )
    
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Yangi parolni takrorlang'
        }),
        label="Yangi parolni takrorlang"
    )
    
    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
    
    def clean_current_password(self):
        current_password = self.cleaned_data.get('current_password')
        if not self.user.check_password(current_password):
            raise forms.ValidationError("Joriy parol noto'g'ri.")
        return current_password
    
    def clean_new_password2(self):
        password1 = self.cleaned_data.get('new_password1')
        password2 = self.cleaned_data.get('new_password2')
        
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError("Yangi parollar mos kelmayapti.")
        
        return password2
    
    def save(self, commit=True):
        self.user.set_password(self.cleaned_data['new_password1'])
        if commit:
            self.user.save()
        return self.user 