from django.urls import path
from . import views

app_name = 'restaurants'

urlpatterns = [
    path('', views.restaurant_list, name='list'),
    path('create/', views.restaurant_create, name='create'),
    path('<int:pk>/', views.restaurant_detail, name='detail'),
    path('<int:pk>/edit/', views.restaurant_update, name='update'),
    path('<int:pk>/toggle/', views.restaurant_toggle, name='toggle'),
    path('<int:pk>/delete/', views.restaurant_delete, name='delete'),
]
