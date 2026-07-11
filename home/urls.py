from django.urls import path
from . import views

app_name = 'home'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login, name='login'),
    path('user/create/', views.create_user, name='create_user'),
    path('patients/', views.patients, name='patients'),
    path('patients/new/', views.patient_create, name='patient_create'),
    path('patients/<str:id>/edit/', views.patient_edit, name='patient_edit'),
    path('patients/<str:id>/', views.patient_detail, name='patient_detail'),
]
