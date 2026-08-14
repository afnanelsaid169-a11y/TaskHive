from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('task/new/', views.task_create, name='task_create'),
    path('task/<int:pk>/', views.task_detail, name='task_detail'),
    path('task/<int:pk>/delete/', views.task_delete, name='task_delete'), 
    path('task/<int:task_pk>/bid/<int:bid_pk>/choose/', views.choose_bid, name='choose_bid'),
]