from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import User, Category, Announcement, Rating, Image


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('phone_number', 'get_full_name', 'user_type', 'rating', 'is_active', 'date_joined')
    list_filter = ('user_type', 'is_active', 'date_joined')
    search_fields = ('phone_number', 'first_name', 'last_name', 'email')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Shaxsiy ma\'lumotlar', {'fields': ('first_name', 'last_name', 'email', 'profile_image')}),
        ('Foydalanuvchi turi', {'fields': ('user_type',)}),
        ('Reyting', {'fields': ('rating',)}),
        ('Ruxsatlar', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Muhim sanalar', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'first_name', 'last_name', 'email', 'user_type', 'password1', 'password2'),
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name() or obj.phone_number
    get_full_name.short_description = 'To\'liq ism'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related()


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    ordering = ('name',)
    
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'image')
        }),
    )


class ImageInline(admin.TabularInline):
    model = Image
    extra = 1
    fields = ('image', 'caption', 'is_primary')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'price', 'status', 'created_at', 'get_primary_image')
    list_filter = ('status', 'category', 'created_at', 'user__user_type')
    search_fields = ('title', 'description', 'user__phone_number', 'user__first_name', 'user__last_name')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('title', 'description', 'category', 'user')
        }),
        ('Narx va miqdor', {
            'fields': ('price', 'quantity', 'unit')
        }),
        ('Manzil va aloqa', {
            'fields': ('location', 'contact_phone')
        }),
        ('Holat', {
            'fields': ('status',)
        }),
    )
    
    inlines = [ImageInline]
    
    def get_primary_image(self, obj):
        primary_image = obj.images.filter(is_primary=True).first()
        if primary_image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover;" />', primary_image.image.url)
        return "Rasm yo'q"
    get_primary_image.short_description = 'Asosiy rasm'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'category').prefetch_related('images')


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('announcement', 'user', 'rater', 'rating', 'created_at')
    list_filter = ('rating', 'created_at', 'user__user_type', 'rater__user_type')
    search_fields = ('announcement__title', 'user__phone_number', 'rater__phone_number', 'comment')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('announcement', 'user', 'rater')
        }),
        ('Baho', {
            'fields': ('rating', 'comment')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('announcement', 'user', 'rater')


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ('announcement', 'caption', 'is_primary', 'created_at', 'get_image_preview')
    list_filter = ('is_primary', 'created_at', 'announcement__category')
    search_fields = ('caption', 'announcement__title')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('announcement', 'image', 'caption')
        }),
        ('Holat', {
            'fields': ('is_primary',)
        }),
    )
    
    def get_image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 100px; height: 100px; object-fit: cover;" />', obj.image.url)
        return "Rasm yo'q"
    get_image_preview.short_description = 'Rasm'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('announcement')


# Настройка админки
admin.site.site_header = "AgroSavdo Admin"
admin.site.site_title = "AgroSavdo Admin Portal"
admin.site.index_title = "AgroSavdo boshqaruvi"
