from django.shortcuts import render
from django.http import JsonResponse
from .models import User

# Create your views here.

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
                return JsonResponse({'error': 'User not found'}, status=404)

            user_data = {
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            } 

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
        return JsonResponse(user_data)

def create_user(request):
    if request.method == 'POST':
        data = request.POST
        try: 
            if User.objects.filter(username=data['username']).exists():
                return JsonResponse({'error': 'Username already exists'}, status=409)
            user = User.objects.create(
                username = data['username'],
                first_name = data['first_name'],
                last_name = data['last_name'],
                password = data['password'],
                role = data['role'],
            )
        except Exception as e:
            return JsonResponse({'Unknown Error': str(e)}, status=400)
        return JsonResponse(user.values(), safe=False)

def delete_user(request, username):
    if request.method == 'DELETE':
        try: 
            user = User.objects.filter(username=username)
            if not user.exists():
                return JsonResponse({'error': 'User not found'}, status=404)
            user.delete()
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
        return JsonResponse({'success': 'User deleted successfully'}, safe=False)

# DEFINE PATIENT API FUNCTION VIEWS ---