from django.urls import path
from . import views

app_name = 'main'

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
    path('patients/create/', views.create_patient, name='create_patient'),
    path('patients/update/<str:id>/', views.update_patient, name='update_patient'),
    path('patients/delete/<str:id>/', views.delete_patient, name='delete_patient'),
    path('patients/<str:id>/', views.get_patient, name='get_patient'),
    
    # MEDICAL RECORD API URLS
    path('patients/<str:patient_id>/records/', views.get_patient_records, name='get_patient_records'),
    path('patients/<str:patient_id>/records/create/', views.create_patient_record, name='create_patient_record'),
]