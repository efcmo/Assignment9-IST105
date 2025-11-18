from django.contrib import admin
from django.urls import path
from logs import views

urlpatterns = [
    path('', views.index),
    path('add/', views.add_log),
    path('token/', views.get_token),
    path('devices/', views.list_devices),
    path('interfaces/<str:ip>/', views.device_interfaces),
]

