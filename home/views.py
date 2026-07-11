from django.shortcuts import render

def home(request):
    return render(request, "home/index.html")

def login(request):
    return render(request, "home/login.html")

def create_user(request):
    return render(request, "home/create_user.html")

def patients(request):
    return render(request, "home/patients.html")

def patient_create(request):
    return render(request, "home/patient_form.html", {"mode": "create"})

def patient_edit(request, id):
    return render(request, "home/patient_form.html", {"mode": "edit", "patient_id": id})

def patient_detail(request, id):
    return render(request, "home/patient_detail.html", {"patient_id": id})
