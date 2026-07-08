from django.urls import path
from . import views

urlpatterns = [
    # USER LOGIN
    path('login/', views.login, name='login'),
    
    # USER API URLS
    path('users/', views.get_users_list, name='get_users_list'),
    path('user/<str:username>/', views.get_user, name='get_user'),
    path('users/create/', views.create_user, name='create_user'),
    path('users/delete/<str:username>/', views.delete_user, name='delete_user'),

    # PATIENT API URLS
    path('patients/', views.search_patients, name='search_patients'),
]