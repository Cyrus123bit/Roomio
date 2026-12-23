from django.shortcuts import render


# Main homepage
def home(request):
    return render(request, 'authentication/choose_login.html')


# Owner dashboard
def owner_dashboard(request):
    from owners.views import owner_dashboard as owners_dashboard
    return owners_dashboard(request)