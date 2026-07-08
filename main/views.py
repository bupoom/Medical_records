from django.shortcuts import render
from django.http import JsonResponse, Http404
from django.contrib.auth.decorators import login_required, user_passes_test

from .models import User, Patient, MedicalRecord

# SERVICE FUNCTION
def is_manager_or_admin(user):
    return user.is_authenticated and getattr(user, 'role', '') in ['admin']

# Create your views here.

# DEFINE LOGIN API FUNCTION VIEWS --- 
def login(request):
    if request.method == 'POST':
        try: 
            data = request.POST
            if not User.objects.filter(username=data['username']).exists():
                raise Http404('Username not found')
            user = User.objects.get(username=data['username'])
            if user is None:    
                raise Http404('User not found')
            user_data = {
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            } 
        except Exception as e:
            return JsonResponse({'Unknown Error': str(e)}, status=500)
        return JsonResponse(user_data)

# DEFINE USER API FUNCTION VIEWS ---
def get_users_list(request):
    if request.method == 'GET':
        try:
            users = User.objects.all()
            return JsonResponse(list(users.values()), safe=False)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

def get_user(request,username):
    if request.method == 'GET':
        try:
            user = User.objects.get(username=username)
            if user is None:    
                raise Http404("User not found")

            user_data = {
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            } 

        except Exception as e:
            return JsonResponse({'Unknown Error': str(e)}, status=500)
        return JsonResponse(user_data)

@user_passes_test(is_manager_or_admin)
def create_user(request):
    if request.method == 'POST':
        try: 
            data = request.POST
            if User.objects.filter(username=data['username']).exists():
                raise Http404('Username already exists')
            user = User.objects.create(
                username = data['username'],
                first_name = data['first_name'],
                last_name = data['last_name'],
                password = data['password'],
                role = data['role'],
            )

            user_data = {
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            }
        except Exception as e:
            return JsonResponse({'Unknown Error': str(e)}, status=500)
        return JsonResponse(user_data)

def delete_user(request, username):
    if request.method == 'DELETE':
        try: 
            user = User.objects.filter(username=username)
            if not user.exists():
                raise Http404('User not found')
            user.delete()
        except Exception as e:
            return JsonResponse({'Unknown Error': str(e)}, status=500)
        return JsonResponse({'success': 'User deleted successfully'}, safe=False)

# DEFINE PATIENT API FUNCTION VIEWS ---
def search_patients(request):
    if request.method == 'GET':
        ordering_field = request.POST.get('ordering_field')
        ordering_direction = request.POST.get('ordering_direction')
        search_value = request.POST.get('search_value')
        try:
            if search_value:
                patients = Patient.objects.filter(
                    Q(first_name__icontains=search_value) | 
                    Q(last_name__icontains=search_value) | 
                    Q(id__icontains=search_value)
                ).order_by(ordering_field)
            else:
                patients = Patient.objects.all().order_by(ordering_field)


            return JsonResponse(list(patients.values()), safe=False)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)