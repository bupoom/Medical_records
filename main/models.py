from django.db import models

def get_role():
    return [
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('pharmacist', 'Pharmacist'),
        ('technician', 'Technician'),
        ('clerk', 'Clerk'),
    ]

def get_gender():
    return [
        ('male', 'Male'),
        ('female', 'Female'),
    ]

# Create your models here.
class User(models.Model):
    username = models.CharField(max_length=255, primary_key=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=64, choices=get_role())

    class Meta:
        ordering = ['username']

    def __str__(self):
        return self.username

class Patient(models.Model):
    id = models.CharField(max_length=64, primary_key=True,)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=6, choices=get_gender())
    allergies = models.CharField(max_length=255)

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    date = models.DateField()
    symptoms = models.CharField(max_length=255)
    diagnosis = models.TextField()
    treatment = models.TextField()
    notes = models.TextField()
