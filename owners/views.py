
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction

from .forms import OwnerRegistrationForm
from .models import Owner


def _is_owner(user):
    return user.is_staff or Owner.objects.filter(user=user).exists()


def owner_register(request):
    if request.user.is_authenticated and _is_owner(request.user):
        return redirect('owner_dashboard')

    if request.method == 'POST':
        form = OwnerRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Owner.objects.create(
                    user=user,
                    full_name=form.cleaned_data['full_name'],
                    email=form.cleaned_data['email'],
                    phone=form.cleaned_data['phone'],
                    hostel_name=form.cleaned_data['hostel_name'],
                    hostel_address=form.cleaned_data['hostel_address'],
                )
            messages.success(
                request,
                'Your owner account has been created. Please log in.',
            )
            return redirect('owner_login')
    else:
        form = OwnerRegistrationForm()

    return render(request, 'owner/owner_register.html', {'form': form})


def owner_login(request):
    # If an owner is already logged in, open the dashboard
    if request.user.is_authenticated:
        if _is_owner(request.user):
            return redirect('owner_dashboard')
        messages.error(request, 'You do not have owner access.')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            if _is_owner(user):
                login(request, user)
                return redirect('owner_dashboard')
            else:
                messages.error(
                    request,
                    'Access denied. Only owners can log in here.'
                )
        else:
            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(request, 'owner/owner_login.html')


@login_required(login_url='owner_login')
def owner_dashboard(request):
    if not _is_owner(request.user):
        logout(request)
        messages.error(request, 'You are not authorized to access this page.')
        return redirect('owner_login')

    owner = Owner.objects.filter(user=request.user).first()
    return render(request, 'owner/dashboard.html', {'owner': owner})


@login_required(login_url='owner_login')
@require_POST
def owner_logout(request):
    if not request.user.is_staff:
        logout(request)
        return redirect('owner_login')

    logout(request)
    return redirect('owner_login')
