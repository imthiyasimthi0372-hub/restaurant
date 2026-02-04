from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.order_list, name='list'),
    path('create/', views.order_create, name='create'),
    path('<int:pk>/', views.order_detail, name='detail'),
    path('<int:pk>/add-item/', views.order_add_item, name='add_item'),
    path('<int:pk>/items/<int:item_pk>/update/', views.order_update_item, name='update_item'),
    path('<int:pk>/items/<int:item_pk>/remove/', views.order_remove_item, name='remove_item'),
    path('<int:pk>/status/', views.order_status, name='status'),
    path('<int:pk>/delete/', views.order_delete, name='delete'),
]
