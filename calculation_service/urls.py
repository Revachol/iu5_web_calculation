"""
URL configuration for calculation_service project.
"""
from django.urls import path, include

urlpatterns = [
    path('api/', include('calculator.urls')),
]

