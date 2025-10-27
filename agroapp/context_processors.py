from .models import Category

def categories_processor(request):
    """Context processor to make categories available globally"""
    return {
        'categories': Category.objects.all()
    } 