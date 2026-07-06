from django.urls import path
from . import views

urlpatterns = [
    # USER API URLS
    path('users/', views.get_users_list, name='get_users_list'),
    path('user/<str:username>/', views.get_user, name='get_user'),
    path('users/create/', views.create_user, name='create_user'),
    path('users/delete/<str:username>/', views.delete_user, name='delete_user'),

    # PATIENT API URLS
    path('patients/', views.get_patients_list, name='get_patients_list'),
    path('patient/<str:id>/', views.get_patient, name='get_patient'),
    path('patients/create/', views.create_patient, name='create_patient'),
    path('patients/delete/<str:id>/', views.delete_patient, name='delete_patient'),
]