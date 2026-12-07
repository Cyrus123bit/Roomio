from django.shortcuts import render 

def home(request):
    return render(request, 'home.html')

def owner_dashboard(request):
    return render(request, 'owner/dashboard.html')