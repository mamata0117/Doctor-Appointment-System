from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from .forms import PatientRegisterForm


def home(request):
    return render(request, 'accounts/home.html')


# new user is always a patient (default role in the model)
def patient_register(request):
    if request.user.is_authenticated:
        return redirect('after_login')

    form = PatientRegisterForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Account created. Please login.')
        return redirect('login')
    return render(request, 'accounts/register.html', {'form': form})


# send each role to its own page
@login_required
def after_login(request):
    if request.user.role == 'admin':
        return redirect('admin:index')
    if request.user.role == 'doctor':
        return redirect('doctor_home')
    return redirect('patient_home')


@login_required
def patient_home(request):
    # only patient can open this page
    if request.user.role != 'patient':
        raise PermissionDenied
    return render(request, 'accounts/patient_home.html')


@login_required
def doctor_home(request):
    # only doctor can open this page
    if request.user.role != 'doctor':
        raise PermissionDenied
    return render(request, 'accounts/doctor_home.html')
