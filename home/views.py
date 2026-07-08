from django.shortcuts import render

# Create your views here.
def home(request):
    return render(request, "home/index.html")

def login(request):
    return render(request, "home/login.html")

def create_user(request):
    return render(request, "home/create_user.html")

