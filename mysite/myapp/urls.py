from django.urls import path
from . import views

urlpatterns = [
    path('rooms/', views.index, name='index'),
    path('rooms/<slug:slug>/join/', views.join, name='join'),
    path('rooms/<slug:slug>/', views.room, name='room'),
]
