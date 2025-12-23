from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),          # http://127.0.0.1:8000/
    path('about/', views.about),   # http://127.0.0.1:8000/about/ then hit enter 
    path('contact/', views.contact) # http://127.0.0.1:8000/contact/ then hit enter simply
]