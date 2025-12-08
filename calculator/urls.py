"""
URL configuration for calculator app.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.calculate_price, name='calculate_price'),
    path('health/', views.health_check, name='health_check'),
]

