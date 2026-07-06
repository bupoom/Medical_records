from django.shortcuts import render
from django.http import JsonResponse
from .models import User

# Create your views here.
def GET_USER_LIST(request):
    if request.method == 'GET':
        users = User.objects.all()
        return JsonResponse(list(users.values()), safe=False)