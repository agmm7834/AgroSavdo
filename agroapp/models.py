from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MinValueValidator, MaxValueValidator
import os


class UserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('Telefon raqami majburiy')
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('user_type', 'dehqon')  # Default user type

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(phone_number, password, **extra_fields)


def user_profile_image_path(instance, filename):
    """Функция для определения пути сохранения изображения профиля пользователя"""
    ext = filename.split('.')[-1]
    filename = f'profile_images/user_{instance.id}.{ext}'
    return filename


class User(AbstractUser):
    """Модель пользователя с расширенными полями"""
    USER_TYPE_CHOICES = [
        ('dehqon', 'Dehqon'),
        ('sotib_oluvchi', 'Sotib oluvchi'),
    ]
    
    username = models.CharField(max_length=150, blank=True, null=True, unique=True)
    phone_number = models.CharField(max_length=15, unique=True, verbose_name="Telefon raqami")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, verbose_name="Foydalanuvchi turi")
    rating = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)], verbose_name="Reyting")
    profile_image = models.ImageField(
        upload_to=user_profile_image_path, 
        blank=True, 
        null=True, 
        verbose_name="Profil rasmi"
    )
    # Location fields
    region_id = models.IntegerField(blank=True, null=True, verbose_name="Viloyat ID")
    district_id = models.IntegerField(blank=True, null=True, verbose_name="Tuman ID")
    quarter_id = models.IntegerField(blank=True, null=True, verbose_name="MFY ID")
    
    objects = UserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['user_type']
    
    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
    
    def __str__(self):
        return f"{self.get_full_name() or self.phone_number} ({self.get_user_type_display()})"
    
    def get_user_type_display(self):
        return dict(self.USER_TYPE_CHOICES).get(self.user_type, self.user_type)


class Category(models.Model):
    """Модель категории товаров"""
    name = models.CharField(max_length=100, verbose_name="Nomi")
    description = models.TextField(blank=True, verbose_name="Tavsif")
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name="Rasm")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    
    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Announcement(models.Model):
    """Модель объявления"""
    STATUS_CHOICES = [
        ('active', 'Faol'),
        ('draft', 'Qoralama'),
        ('inactive', 'O\'chirilgan'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Sarlavha")
    description = models.TextField(verbose_name="Tavsif")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")
    quantity = models.PositiveIntegerField(verbose_name="Miqdori")
    unit = models.CharField(max_length=50, verbose_name="Birlik")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Kategoriya")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Foydalanuvchi")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Holati")
    location = models.CharField(max_length=200, verbose_name="Manzil")
    contact_phone = models.CharField(max_length=15, verbose_name="Aloqa telefon raqami")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqti")
    
    class Meta:
        verbose_name = "E'lon"
        verbose_name_plural = "E'lonlar"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.get_full_name() or self.user.phone_number}"


class Rating(models.Model):
    """Модель рейтинга"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_ratings', verbose_name="Foydalanuvchi")
    rater = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_ratings', verbose_name="Baholovchi")
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='received_ratings', verbose_name="E'lon")
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Baho")
    comment = models.TextField(blank=True, verbose_name="Izoh")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    
    class Meta:
        verbose_name = "Reyting"
        verbose_name_plural = "Reytinglar"
        unique_together = ['user', 'rater', 'announcement']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.rater.get_full_name() or self.rater.phone_number} -> {self.user.get_full_name() or self.user.phone_number}: {self.rating}"


class Image(models.Model):
    """Модель изображения"""
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='images', verbose_name="E'lon")
    image = models.ImageField(upload_to='announcements/', verbose_name="Rasm")
    caption = models.CharField(max_length=200, blank=True, verbose_name="Sarlavha")
    is_primary = models.BooleanField(default=False, verbose_name="Asosiy rasm")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    
    class Meta:
        verbose_name = "Rasm"
        verbose_name_plural = "Rasmlar"
        ordering = ['-is_primary', 'created_at']
    
    def __str__(self):
        return f"{self.announcement.title} - {self.caption or 'Rasm'}"
    
    def save(self, *args, **kwargs):
        # Если это основное изображение, снимаем флаг с других изображений этого объявления
        if self.is_primary:
            Image.objects.filter(announcement=self.announcement, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)
