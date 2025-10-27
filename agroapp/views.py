import json
import os
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import User, Announcement, Category, Rating, Image
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm, 
    AnnouncementForm, RatingForm, ImageUploadForm, SearchForm, PasswordChangeForm
)


def load_regions_data():
    """Load regions data from JSON file"""
    try:
        json_file_path = os.path.join(settings.BASE_DIR, 'regions.json')
        with open(json_file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data
    except Exception as e:
        print(f"Error loading regions: {e}")
        return {'regions': []}


def get_region_choices():
    """Get region choices for form"""
    data = load_regions_data()
    regions = data.get('regions', [])
    choices = [('', 'Barcha viloyatlar')]
    for region in regions:
        choices.append((region['id'], region['name']))
    return choices


def get_location_choices():
    """Get location choices for announcement form"""
    data = load_regions_data()
    regions = data.get('regions', [])
    districts = data.get('districts', [])
    
    choices = [('', 'Manzilni tanlang')]
    
    # Add regions
    for region in regions:
        choices.append((f"region_{region['id']}", region['name']))
    
    # Add districts
    for district in districts:
        region_name = next((r['name'] for r in regions if r['id'] == district['region_id']), '')
        choices.append((f"district_{district['id']}", f"{district['name']}, {region_name}"))
    
    return choices


def home(request):
    """Главная страница"""
    # Получаем все активные объявления с рейтингами
    announcements = Announcement.objects.filter(status='active').annotate(
        avg_rating=Avg('received_ratings__rating')
    )
    
    # Сортировка
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'latest':
        announcements = announcements.order_by('-created_at')
    elif sort_by == 'new':
        # Новые объявления (за последние 7 дней)
        from datetime import datetime, timedelta
        from django.utils import timezone
        week_ago = timezone.now() - timedelta(days=7)
        announcements = announcements.filter(created_at__gte=week_ago).order_by('-created_at')
    elif sort_by == 'cheap':
        announcements = announcements.order_by('price')
    else:
        announcements = announcements.order_by('-created_at')  # По умолчанию
    
    # Создаем форму поиска с регионами
    search_form = SearchForm(request.GET)
    search_form.fields['region_id'].choices = get_region_choices()
    
    # Фильтрация по поиску
    if search_form.is_valid():
        query = search_form.cleaned_data.get('query')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        category = search_form.cleaned_data.get('category')
        user_type = search_form.cleaned_data.get('user_type')
        region_id = search_form.cleaned_data.get('region_id')
        
        if query:
            announcements = announcements.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query) |
                Q(location__icontains=query)
            )
        
        if min_price:
            announcements = announcements.filter(price__gte=min_price)
        
        if max_price:
            announcements = announcements.filter(price__lte=max_price)
        
        if category:
            announcements = announcements.filter(category=category)
        
        if user_type:
            announcements = announcements.filter(user__user_type=user_type)
        
        if region_id and region_id != '':
            try:
                region_id_int = int(region_id)
                announcements = announcements.filter(user__region_id=region_id_int)
            except (ValueError, TypeError):
                pass  # Skip invalid region_id values
    
    # Пагинация
    paginator = Paginator(announcements, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Получаем категории для фильтра
    categories = Category.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'search_form': search_form,
        'total_announcements': announcements.count(),
        'current_sort': sort_by,
    }
    
    return render(request, 'agroapp/home.html', context)


def register(request):
    """Регистрация пользователя"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Muvaffaqiyatli ro'yxatdan o'tdingiz!")
            return redirect('agroapp:home')
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = UserRegistrationForm()
    
    # Загружаем данные регионов и районов для инициализации формы
    regions_data = load_regions_data()
    regions = regions_data.get('regions', [])
    districts = regions_data.get('districts', [])
    
    context = {
        'form': form,
        'regions': regions,
        'districts': districts,
    }
    
    return render(request, 'agroapp/register.html', context)


def user_login(request):
    """Вход пользователя"""
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Xush kelibsiz, {user.get_full_name() or user.phone_number}!")
                return redirect('agroapp:home')
            else:
                messages.error(request, "Telefon raqami yoki parol noto'g'ri.")
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = UserLoginForm()
    
    return render(request, 'agroapp/login.html', {'form': form})


@login_required
def user_logout(request):
    """Выход пользователя"""
    logout(request)
    messages.success(request, "Tizimdan chiqdingiz.")
    return redirect('agroapp:home')


@login_required
def profile(request):
    """Профиль пользователя"""
    user = request.user
    
    # Получаем объявления пользователя
    user_announcements = Announcement.objects.filter(user=user).order_by('-created_at')
    
    # Статистика
    active_announcements = user_announcements.filter(status='active').count()
    draft_announcements = user_announcements.filter(status='draft').count()
    inactive_announcements = user_announcements.filter(status='inactive').count()
    
    # Получаем рейтинги пользователя
    received_ratings = Rating.objects.filter(user=user).order_by('-created_at')
    average_rating = received_ratings.aggregate(Avg('rating'))['rating__avg'] or 0
    
    context = {
        'user': user,
        'announcements': user_announcements,
        'active_count': active_announcements,
        'draft_count': draft_announcements,
        'inactive_count': inactive_announcements,
        'received_ratings': received_ratings,
        'average_rating': round(average_rating, 1),
    }
    
    return render(request, 'agroapp/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil muvaffaqiyatli yangilandi!")
            return redirect('agroapp:profile')
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = UserProfileForm(instance=request.user)
    
    # Загружаем данные регионов и районов для инициализации формы
    regions_data = load_regions_data()
    regions = regions_data.get('regions', [])
    districts = regions_data.get('districts', [])
    
    context = {
        'form': form,
        'regions': regions,
        'districts': districts,
    }
    
    return render(request, 'agroapp/edit_profile.html', context)


@login_required
def change_password(request):
    """Смена пароля"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Parol muvaffaqiyatli o'zgartirildi!")
            return redirect('agroapp:profile')
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'agroapp/change_password.html', {'form': form})


@login_required
def create_announcement(request):
    """Создание объявления"""
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.user = request.user
            announcement.save()
            
            # Обработка загруженных изображений
            images = request.FILES.getlist('images')
            for i, image_file in enumerate(images):
                Image.objects.create(
                    announcement=announcement,
                    image=image_file,
                    is_primary=(i == 0)  # Первое изображение становится основным
                )
            
            messages.success(request, "E'lon muvaffaqiyatli yaratildi!")
            return redirect('agroapp:announcement_detail', pk=announcement.pk)
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = AnnouncementForm()
        # Populate location choices
        form.fields['location'].choices = get_location_choices()
        # Set default contact phone to user's phone number
        form.fields['contact_phone'].initial = request.user.phone_number
    
    return render(request, 'agroapp/create_announcement.html', {'form': form})


def announcement_detail(request, pk):
    """Детальная страница объявления"""
    announcement = get_object_or_404(Announcement, pk=pk)
    
    # Получаем изображения объявления
    images = announcement.images.all()
    
    # Получаем рейтинги для этого объявления
    ratings = Rating.objects.filter(announcement=announcement).order_by('-created_at')
    average_rating = ratings.aggregate(Avg('rating'))['rating__avg'] or 0
    
    # Проверяем, оценил ли текущий пользователь это объявление
    user_rating = None
    if request.user.is_authenticated:
        user_rating = Rating.objects.filter(
            announcement=announcement,
            rater=request.user
        ).first()
    
    # Форма для оценки
    rating_form = RatingForm()
    
    context = {
        'announcement': announcement,
        'images': images,
        'ratings': ratings,
        'average_rating': round(average_rating, 1),
        'user_rating': user_rating,
        'rating_form': rating_form,
    }
    
    return render(request, 'agroapp/announcement_detail.html', context)


@login_required
@require_POST
def rate_announcement(request, pk):
    """Оценка объявления"""
    announcement = get_object_or_404(Announcement, pk=pk)
    
    # Пользователь не может оценить свое объявление
    if announcement.user == request.user:
        messages.error(request, "O'zingizning e'loningizni baholay olmaysiz.")
        return redirect('agroapp:announcement_detail', pk=pk)
    
    form = RatingForm(request.POST)
    if form.is_valid():
        rating = form.save(commit=False)
        rating.announcement = announcement
        rating.user = announcement.user
        rating.rater = request.user
        
        # Проверяем, не оценивал ли уже пользователь это объявление
        existing_rating = Rating.objects.filter(
            announcement=announcement,
            rater=request.user
        ).first()
        
        if existing_rating:
            existing_rating.rating = rating.rating
            existing_rating.comment = rating.comment
            existing_rating.save()
            messages.success(request, "Baho muvaffaqiyatli yangilandi!")
        else:
            rating.save()
            messages.success(request, "Baho muvaffaqiyatli qo'shildi!")
        
        # Обновляем средний рейтинг пользователя (если нужно)
        user_ratings = Rating.objects.filter(user=announcement.user)
        avg_rating = user_ratings.aggregate(Avg('rating'))['rating__avg'] or 0
        announcement.user.rating = round(avg_rating, 1)
        announcement.user.save()
        
    else:
        messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    
    return redirect('agroapp:announcement_detail', pk=pk)


@login_required
def edit_announcement(request, pk):
    """Редактирование объявления"""
    announcement = get_object_or_404(Announcement, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, instance=announcement)
        if form.is_valid():
            form.save()
            messages.success(request, "E'lon muvaffaqiyatli yangilandi!")
            return redirect('agroapp:announcement_detail', pk=pk)
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = AnnouncementForm(instance=announcement)
        # Populate location choices
        form.fields['location'].choices = get_location_choices()
        # Set default contact phone to user's phone number
        form.fields['contact_phone'].initial = request.user.phone_number
    
    # Получаем изображения объявления
    images = announcement.images.all()
    
    context = {
        'form': form,
        'announcement': announcement,
        'images': images,
    }
    
    return render(request, 'agroapp/edit_announcement.html', context)


@login_required
def delete_announcement(request, pk):
    """Удаление объявления"""
    announcement = get_object_or_404(Announcement, pk=pk, user=request.user)
    
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, "E'lon muvaffaqiyatli o'chirildi!")
        return redirect('agroapp:profile')
    
    return render(request, 'agroapp/delete_announcement.html', {'announcement': announcement})


@login_required
def change_announcement_status(request, pk):
    """Изменение статуса объявления"""
    announcement = get_object_or_404(Announcement, pk=pk, user=request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['active', 'draft', 'inactive']:
            announcement.status = new_status
            announcement.save()
            messages.success(request, f"E'lon holati '{announcement.get_status_display()}' ga o'zgartirildi!")
        else:
            messages.error(request, "Noto'g'ri holat!")
    
    return redirect('agroapp:profile')


def category_announcements(request, category_id):
    """Объявления по категории"""
    category = get_object_or_404(Category, pk=category_id)
    
    # Получаем объявления этой категории с рейтингами
    announcements = Announcement.objects.filter(
        category=category, 
        status='active'
    ).annotate(
        avg_rating=Avg('received_ratings__rating')
    )
    
    # Сортировка
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'latest':
        announcements = announcements.order_by('-created_at')
    elif sort_by == 'new':
        # Новые объявления (за последние 7 дней)
        from datetime import datetime, timedelta
        from django.utils import timezone
        week_ago = timezone.now() - timedelta(days=7)
        announcements = announcements.filter(created_at__gte=week_ago).order_by('-created_at')
    elif sort_by == 'cheap':
        announcements = announcements.order_by('price')
    else:
        announcements = announcements.order_by('-created_at')  # По умолчанию
    
    # Создаем форму поиска с регионами
    search_form = SearchForm(request.GET)
    search_form.fields['region_id'].choices = get_region_choices()
    
    # Фильтрация по поиску
    if search_form.is_valid():
        query = search_form.cleaned_data.get('query')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        user_type = search_form.cleaned_data.get('user_type')
        region_id = search_form.cleaned_data.get('region_id')
        
        if query:
            announcements = announcements.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query) |
                Q(location__icontains=query)
            )
        
        if min_price:
            announcements = announcements.filter(price__gte=min_price)
        
        if max_price:
            announcements = announcements.filter(price__lte=max_price)
        
        if user_type:
            announcements = announcements.filter(user__user_type=user_type)
        
        if region_id and region_id != '':
            try:
                region_id_int = int(region_id)
                announcements = announcements.filter(user__region_id=region_id_int)
            except (ValueError, TypeError):
                pass  # Skip invalid region_id values
    
    # Пагинация
    paginator = Paginator(announcements, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'page_obj': page_obj,
        'search_form': search_form,
        'total_announcements': announcements.count(),
        'current_sort': sort_by,
    }
    
    return render(request, 'agroapp/category_announcements.html', context)


def user_announcements(request, user_id):
    """Объявления конкретного пользователя"""
    user = get_object_or_404(User, pk=user_id)
    
    # Получаем объявления пользователя с рейтингами
    announcements = Announcement.objects.filter(
        user=user, 
        status='active'
    ).annotate(
        avg_rating=Avg('received_ratings__rating')
    )
    
    # Сортировка
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'latest':
        announcements = announcements.order_by('-created_at')
    elif sort_by == 'new':
        # Новые объявления (за последние 7 дней)
        from datetime import datetime, timedelta
        from django.utils import timezone
        week_ago = timezone.now() - timedelta(days=7)
        announcements = announcements.filter(created_at__gte=week_ago).order_by('-created_at')
    elif sort_by == 'cheap':
        announcements = announcements.order_by('price')
    else:
        announcements = announcements.order_by('-created_at')  # По умолчанию
    
    # Создаем форму поиска с регионами
    search_form = SearchForm(request.GET)
    search_form.fields['region_id'].choices = get_region_choices()
    
    # Фильтрация по поиску
    if search_form.is_valid():
        query = search_form.cleaned_data.get('query')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        category = search_form.cleaned_data.get('category')
        user_type = search_form.cleaned_data.get('user_type')
        region_id = search_form.cleaned_data.get('region_id')
        
        if query:
            announcements = announcements.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query) |
                Q(location__icontains=query)
            )
        
        if min_price:
            announcements = announcements.filter(price__gte=min_price)
        
        if max_price:
            announcements = announcements.filter(price__lte=max_price)
        
        if category:
            announcements = announcements.filter(category=category)
        
        if user_type:
            announcements = announcements.filter(user__user_type=user_type)
        
        if region_id and region_id != '':
            try:
                region_id_int = int(region_id)
                announcements = announcements.filter(user__region_id=region_id_int)
            except (ValueError, TypeError):
                pass  # Skip invalid region_id values
    
    # Пагинация
    paginator = Paginator(announcements, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'profile_user': user,
        'page_obj': page_obj,
        'search_form': search_form,
        'total_announcements': announcements.count(),
        'current_sort': sort_by,
    }
    
    return render(request, 'agroapp/user_announcements.html', context)


@login_required
def upload_image(request, announcement_id):
    """Загрузка изображений для объявления"""
    announcement = get_object_or_404(Announcement, pk=announcement_id, user=request.user)
    
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.announcement = announcement
            image.save()
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'image_id': image.id,
                    'image_url': image.image.url,
                })
            else:
                messages.success(request, "Rasm muvaffaqiyatli yuklandi!")
                return redirect('agroapp:edit_announcement', pk=announcement_id)
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': form.errors})
            else:
                messages.error(request, "Xatolik yuz berdi. Iltimos, ma'lumotlarni tekshiring.")
    else:
        form = ImageUploadForm()
    
    return render(request, 'agroapp/upload_image.html', {
        'form': form,
        'announcement': announcement
    })


@login_required
def delete_image(request, image_id):
    """Удаление изображения"""
    image = get_object_or_404(Image, pk=image_id, announcement__user=request.user)
    
    if request.method == 'POST':
        announcement_id = image.announcement.id
        image.delete()
        messages.success(request, "Rasm muvaffaqiyatli o'chirildi!")
        return redirect('agroapp:edit_announcement', pk=announcement_id)
    
    return render(request, 'agroapp/delete_image.html', {'image': image})


@login_required
@require_POST
def delete_profile_image(request):
    """Удаление профильного изображения"""
    try:
        user = request.user
        if user.profile_image:
            # Delete the file from storage
            user.profile_image.delete(save=False)
            # Clear the field
            user.profile_image = None
            user.save()
            
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False, 'error': 'Profil rasmi mavjud emas'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
@require_http_methods(["GET"])
def load_regions(request):
    """Load regions data from JSON file"""
    try:
        json_file_path = os.path.join(settings.BASE_DIR, 'regions.json')
        with open(json_file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_districts(request, region_id):
    """Get districts for a specific region"""
    try:
        json_file_path = os.path.join(settings.BASE_DIR, 'regions.json')
        with open(json_file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        districts = [district for district in data.get('districts', []) 
                    if district.get('region_id') == int(region_id)]
        return JsonResponse({'districts': districts})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_quarters(request, district_id):
    """Get quarters for a specific district"""
    try:
        json_file_path = os.path.join(settings.BASE_DIR, 'regions.json')
        with open(json_file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        quarters = [quarter for quarter in data.get('quarters', []) 
                   if quarter.get('district_id') == int(district_id)]
        return JsonResponse({'quarters': quarters})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
