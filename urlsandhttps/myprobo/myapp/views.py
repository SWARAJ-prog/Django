from django.shortcuts import render

# Create your views here.

from django.http import HttpResponse

def home(request):
    return HttpResponse("<h1>Welcome to My Django App</h1>")

def about(request):
    return HttpResponse("<h2>This is the About Page</h2>")

def contact(request):
    return HttpResponse("<h3>Contact us at: swarajingale33@gmail.com</h3>")