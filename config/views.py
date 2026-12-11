from django.shortcuts import render

def home(request):
    return render(request, 'authentication/choose_login.html')

def owner_dashboard(request):
    return render(request, 'owner/dashboard.html')