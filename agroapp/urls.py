from django.urls import path
from . import views

app_name = 'agroapp'

urlpatterns = [
    # Главная страница
    path('', views.home, name='home'),
    
    # Аутентификация
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Профиль пользователя
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('profile/delete-image/', views.delete_profile_image, name='delete_profile_image'),
    
    # Объявления
    path('announcement/create/', views.create_announcement, name='create_announcement'),
    path('announcement/<int:pk>/', views.announcement_detail, name='announcement_detail'),
    path('announcement/<int:pk>/edit/', views.edit_announcement, name='edit_announcement'),
    path('announcement/<int:pk>/delete/', views.delete_announcement, name='delete_announcement'),
    path('announcement/<int:pk>/rate/', views.rate_announcement, name='rate_announcement'),
    path('announcement/<int:pk>/status/', views.change_announcement_status, name='change_announcement_status'),
    
    # Изображения
    path('announcement/<int:announcement_id>/upload-image/', views.upload_image, name='upload_image'),
    path('image/<int:image_id>/delete/', views.delete_image, name='delete_image'),
    
    # Категории и пользователи
    path('category/<int:category_id>/', views.category_announcements, name='category_announcements'),
    path('user/<int:user_id>/', views.user_announcements, name='user_announcements'),
    
    # Location data
    path('api/regions/', views.load_regions, name='load_regions'),
    path('api/districts/<int:region_id>/', views.get_districts, name='get_districts'),
    path('api/quarters/<int:district_id>/', views.get_quarters, name='get_quarters'),
] 