import json

from django.core import signing
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from functools import wraps

from .models import User, Patient, MedicalRecord

PATIENT_ORDER_FIELDS = {'id', 'first_name', 'last_name', 'date_of_birth', 'gender'}


def error_response(message, status):
    return JsonResponse({'error': message}, status=status)


# DECORATOR FUNCTIONS

def token_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return error_response('Unauthorized - Missing or invalid token', 401)

        token = auth_header.split(' ', 1)[1]

        try:
            payload = signing.loads(token, max_age=86400)
            request.user_payload = payload
        except signing.SignatureExpired:
            return error_response('Unauthorized - Token expired', 401)
        except signing.BadSignature:
            return error_response('Unauthorized - Invalid token', 401)

        return view_func(request, *args, **kwargs)
    return _wrapped_view


def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request, 'user_payload'):
            return error_response('Unauthorized - Authentication required', 401)

        try:
            user = User.objects.get(username=request.user_payload['username'])
            if user.role != 'admin':
                return error_response('Forbidden - Admin access required', 403)
        except User.DoesNotExist:
            return error_response('Unauthorized - User no longer exists', 401)

        return view_func(request, *args, **kwargs)
    return _wrapped_view


def user_to_dict(user):
    return {
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
    }


def patient_to_dict(patient):
    return {
        'id': patient.id,
        'first_name': patient.first_name,
        'last_name': patient.last_name,
        'date_of_birth': patient.date_of_birth.isoformat() if patient.date_of_birth else None,
        'gender': patient.gender,
        'allergies': patient.allergies,
        'in_charge': patient.in_charge.username if patient.in_charge else None,
    }


def medical_record_to_dict(record):
    return {
        'id': record.id,
        'patient_id': record.patient.id,
        'date': record.date.isoformat() if record.date else None,
        'symptoms': record.symptoms,
        'diagnosis': record.diagnosis,
        'treatment': record.treatment,
        'notes': record.notes,
    }


def validation_error_response(exc):
    return JsonResponse({'error': 'Invalid data', 'details': exc.message_dict}, status=400)


# LOGIN API ---

@csrf_exempt
@require_http_methods(['POST'])
def login(request):
    data = request.POST
    if 'username' not in data or 'password' not in data:
        return error_response('Username and password are required', 400)

    try:
        user = User.objects.get(username=data['username'])
    except User.DoesNotExist:
        return error_response('Username not found', 404)

    if not user.check_password(data['password']):
        return error_response('Invalid password', 401)

    token = signing.dumps({'username': user.username})

    return JsonResponse({
        'username': user.username,
        'role': user.role,
        'token': token,
    })


# USER API ---

@token_required
@require_http_methods(['GET'])
def get_users_list(request):
    users = User.objects.all()
    return JsonResponse([user_to_dict(u) for u in users], safe=False)


@token_required
@require_http_methods(['GET'])
def get_user(request, username):
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return error_response('User not found', 404)
    return JsonResponse(user_to_dict(user))


@csrf_exempt
@token_required
@admin_required
@require_http_methods(['POST'])
def create_user(request):
    data = request.POST
    required_fields = ['username', 'first_name', 'last_name', 'password', 'role']
    missing = [f for f in required_fields if not data.get(f)]
    if missing:
        return error_response(f'Missing required field(s): {", ".join(missing)}', 400)

    if User.objects.filter(username=data['username']).exists():
        return error_response('Username already exists', 409)

    user = User(
        username=data['username'],
        first_name=data['first_name'],
        last_name=data['last_name'],
        role=data['role'],
    )
    user.set_password(data['password'])

    try:
        user.full_clean()
    except ValidationError as exc:
        return validation_error_response(exc)

    user.save()
    return JsonResponse(user_to_dict(user), status=201)


@csrf_exempt
@token_required
@admin_required
@require_http_methods(['DELETE'])
def delete_user(request, username):
    deleted, _ = User.objects.filter(username=username).delete()
    if not deleted:
        return error_response('User not found', 404)
    return JsonResponse({'success': 'User deleted successfully'})


# PATIENT API ---

@token_required
@require_http_methods(['GET'])
def search_patients(request):
    ordering_field = request.GET.get('ordering_field')
    search_value = request.GET.get('search_value')
    in_charge_username = request.GET.get('in_charge')

    if search_value:
        patients = Patient.objects.filter(
            Q(first_name__icontains=search_value) |
            Q(last_name__icontains=search_value) |
            Q(id__icontains=search_value)
        )
    else:
        patients = Patient.objects.all()
        
    if in_charge_username:
        patients = patients.filter(in_charge__username=in_charge_username)

    if ordering_field:
        if ordering_field.lstrip('-') not in PATIENT_ORDER_FIELDS:
            return error_response(f'Invalid ordering_field: {ordering_field}', 400)
        patients = patients.order_by(ordering_field)

    return JsonResponse([patient_to_dict(p) for p in patients], safe=False)


@token_required
@require_http_methods(['GET'])
def get_patient(request, id):
    try:
        patient = Patient.objects.get(id=id)
    except Patient.DoesNotExist:
        return error_response('Patient not found', 404)
    return JsonResponse(patient_to_dict(patient))


@csrf_exempt
@token_required
@require_http_methods(['POST'])
def create_patient(request):
    try:
        data = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return error_response('Invalid JSON body', 400)

    required_fields = ['id', 'first_name', 'last_name', 'date_of_birth', 'gender']
    missing = [f for f in required_fields if not data.get(f)]
    if missing:
        return error_response(f'Missing required field(s): {", ".join(missing)}', 400)

    if Patient.objects.filter(id=data['id']).exists():
        return error_response('Patient id already exists', 409)
        
    in_charge_user = None
    if 'in_charge' in data and data['in_charge']:
        try:
            in_charge_user = User.objects.get(username=data['in_charge'])
        except User.DoesNotExist:
            return error_response('in_charge user not found', 400)

    patient = Patient(
        id=data['id'],
        first_name=data['first_name'],
        last_name=data['last_name'],
        date_of_birth=data['date_of_birth'],
        gender=data['gender'],
        allergies=data.get('allergies', ''),
        in_charge=in_charge_user
    )

    try:
        patient.full_clean()
    except ValidationError as exc:
        return validation_error_response(exc)

    patient.save()
    return JsonResponse(patient_to_dict(patient), status=201)


@csrf_exempt
@token_required
@require_http_methods(['PUT'])
def update_patient(request, id):
    try:
        patient = Patient.objects.get(id=id)
    except Patient.DoesNotExist:
        return error_response('Patient not found', 404)

    try:
        data = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return error_response('Invalid JSON body', 400)

    for field in ('first_name', 'last_name', 'date_of_birth', 'gender', 'allergies'):
        if field in data:
            setattr(patient, field, data[field])
            
    if 'in_charge' in data:
        if data['in_charge']:
            try:
                patient.in_charge = User.objects.get(username=data['in_charge'])
            except User.DoesNotExist:
                return error_response('in_charge user not found', 400)
        else:
            patient.in_charge = None

    try:
        patient.full_clean()
    except ValidationError as exc:
        return validation_error_response(exc)

    patient.save()
    return JsonResponse(patient_to_dict(patient))


@csrf_exempt
@token_required
@require_http_methods(['DELETE'])
def delete_patient(request, id):
    deleted, _ = Patient.objects.filter(id=id).delete()
    if not deleted:
        return error_response('Patient not found', 404)
    return JsonResponse({'success': 'Patient deleted successfully'})


# MEDICAL RECORD API ---

@token_required
@require_http_methods(['GET'])
def get_patient_records(request, patient_id):
    try:
        patient = Patient.objects.get(id=patient_id)
    except Patient.DoesNotExist:
        return error_response('Patient not found', 404)
    records = MedicalRecord.objects.filter(patient=patient).order_by('-date')
    return JsonResponse([medical_record_to_dict(r) for r in records], safe=False)


@csrf_exempt
@token_required
@require_http_methods(['POST'])
def create_patient_record(request, patient_id):
    try:
        patient = Patient.objects.get(id=patient_id)
    except Patient.DoesNotExist:
        return error_response('Patient not found', 404)
        
    try:
        data = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return error_response('Invalid JSON body', 400)

    required_fields = ['date', 'symptoms', 'diagnosis', 'treatment', 'notes']
    missing = [f for f in required_fields if not data.get(f)]
    if missing:
        return error_response(f'Missing required field(s): {", ".join(missing)}', 400)
        
    record = MedicalRecord(
        patient=patient,
        date=data['date'],
        symptoms=data['symptoms'],
        diagnosis=data['diagnosis'],
        treatment=data['treatment'],
        notes=data['notes']
    )
    
    try:
        record.full_clean()
    except ValidationError as exc:
        return validation_error_response(exc)
        
    record.save()
    return JsonResponse(medical_record_to_dict(record), status=201)
