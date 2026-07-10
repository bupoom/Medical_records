from django.shortcuts import render
from django.http import JsonResponse, Http404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core import signing
from .models import User, Patient, MedicalRecord
from functools import wraps

# DECORATOR FUNCTION
def token_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({'error': 'Unauthorized - Missing or invalid token'}, status=401)
        
        token = auth_header.split(' ')[1]
        
        # Check for admin bypass key
        if token == "ADMIN_BY_PASS_API_KEY":
            request.user_payload = {'username': 'admin'}
            return view_func(request, *args, **kwargs)

        try:
            payload = signing.loads(token, max_age=86400)
            request.user_payload = payload
        except signing.SignatureExpired:
            return JsonResponse({'error': 'Unauthorized - Token expired'}, status=401)
        except signing.BadSignature:
            return JsonResponse({'error': 'Unauthorized - Invalid token'}, status=401)
            
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request, 'user_payload'):
            return JsonResponse({'error': 'Unauthorized - Authentication required'}, status=401)
        
        try:
            user = User.objects.get(username=request.user_payload['username'])
            if user.role != 'admin':
                return JsonResponse({'error': 'Forbidden - Admin access required'}, status=403)
        except User.DoesNotExist:
            return JsonResponse({'error': 'Unauthorized - User no longer exists'}, status=401)
            
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# Create your views here.

# DEFINE LOGIN API FUNCTION VIEWS --- 
def login(request):
    if request.method == 'POST':
        try: 
            data = request.POST 
            if not User.objects.filter(username=data['username']).exists():
                return JsonResponse({'error': 'Username not found'}, status=404)
            user = User.objects.get(username=data['username'])
            
            # Verify password
            if user.password != data.get('password'):
                return JsonResponse({'error': 'Invalid password'}, status=401)
            
            # Create a secure signed token
            token = signing.dumps({'username': user.username})

            user_data = {
                'username': user.username,
                'token': token,
            } 
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
        return JsonResponse(user_data)

# DEFINE USER API FUNCTION VIEWS ---
@token_required
def get_users_list(request):
    if request.method == 'GET':
        try:
            users = User.objects.all()
            return JsonResponse(list(users.values()), safe=False)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

@token_required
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

@token_required
@admin_required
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

@token_required
@admin_required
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
@token_required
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