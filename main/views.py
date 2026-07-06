from django.shortcuts import render
from django.http import JsonResponse, Http404, Http409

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

def create_user(request):
    if request.method == 'POST':
        try: 
            data = request.POST
            if User.objects.filter(username=data['username']).exists():
                raise Http409('Username already exists')
            user = User.objects.create(
                username = data['username'],
                first_name = data['first_name'],
                last_name = data['last_name'],
                password = data['password'],
                role = data['role'],
            )
        except Exception as e:
            return JsonResponse({'Unknown Error': str(e)}, status=500)
        return JsonResponse(user.values(), safe=False)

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