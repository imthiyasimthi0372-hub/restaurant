from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.bill_list, name='list'),
    path('create/<int:order_pk>/', views.bill_create, name='create'),
    path('<int:pk>/', views.bill_detail, name='detail'),
    path('<int:pk>/pay/', views.bill_pay, name='pay'),
    path('<int:pk>/print/', views.bill_print, name='print'),
    path('<int:pk>/pdf/', views.bill_pdf, name='pdf'),
    path('<int:pk>/delete/', views.bill_delete, name='delete'),
]
