from django.urls import path
from . import views

app_name = 'tables'

urlpatterns = [
    path('', views.table_list, name='list'),
    path('create/', views.table_create, name='create'),
    path('<int:pk>/edit/', views.table_update, name='update'),
    path('<int:pk>/status/', views.table_status, name='status'),
    path('<int:pk>/delete/', views.table_delete, name='delete'),
]
