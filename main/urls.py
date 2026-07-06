from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.get_users_list),
    path('user/<str:username>/', views.get_user),
    path('users/create/', views.create_user),
    path('users/delete/<str:username>/', views.delete_user),
]