from django.shortcuts import render


# Main homepage
def home(request):
    return render(request, 'authentication/choose_login.html')


# Owner dashboard
def owner_dashboard(request):
    return render(request, 'owner/dashboard.html')