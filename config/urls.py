"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('restaurants/', include('restaurants.urls')),
    path('employees/', include('employees.urls')),
    path('customers/', include('customers.urls')),
    path('tables/', include('tables.urls')),
    path('menu/', include('menu.urls')),
    path('orders/', include('orders.urls')),
    path('billing/', include('billing.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0] if settings.STATICFILES_DIRS else settings.STATIC_ROOT)
