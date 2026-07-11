from django.db import models
from django.contrib.auth.hashers import make_password, check_password as check_password_hash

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
        ordering = ['first_name', 'last_name']

    def __str__(self):
        return "(" + self.username + ") " + self.first_name + " " + self.last_name

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(raw_password, self.password)

class Patient(models.Model):
    id = models.CharField(max_length=64, primary_key=True,)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=6, choices=get_gender())
    allergies = models.CharField(max_length=255, blank=True, default='')
    in_charge = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='patients')

    class Meta:
        ordering = ['first_name', 'last_name']

    def __str__(self):
        return self.first_name + " " + self.last_name

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    date = models.DateField()
    symptoms = models.CharField(max_length=255)
    diagnosis = models.TextField()
    treatment = models.TextField()
    notes = models.TextField()

    class Meta:
        ordering = ['date']

    def __str__(self):
        return self.patient.first_name + " " + self.patient.last_name + " (" + self.date.strftime("%Y-%m-%d") + ")"
