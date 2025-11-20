from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseForbidden

class RoleAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Define restricted URLs for 'penata' role
        restricted_urls = [
            '/d/clients',
            '/d/users', 
            '/d/giat-perusahaan',
            '/d/dokumen'
        ]
        
        print('Middleware: ', request.path)
        
        # Check if user is authenticated and trying to access restricted URLs
        if request.user.is_authenticated:
            print('Middleware: User is authenticated')
            try:
                # Check if user has profile and role
                if hasattr(request.user, 'profile') and hasattr(request.user.profile, 'role'):
                    print('Middleware: User has profile and role')
                    if request.user.profile.role.name == 'penata':
                        print('Middleware: User is penata')
                        # Check if current path matches any restricted URL
                        current_path = request.path
                        print('Middleware: Current path:', current_path)
                        for restricted_url in restricted_urls:
                            if current_path.startswith(restricted_url):
                                # Redirect to dashboard with error message
                                print('ERR: Anda tidak memiliki akses ke halaman ini.')
                                messages.error(request, 'Anda tidak memiliki akses ke halaman ini.')
                                return redirect('dashboards:index')
            except Exception as e:
                # If there's any error accessing profile or role, allow access
                print('ERR: Anda tidak memiliki akses ke halaman ini.', e)
                pass
        
        response = self.get_response(request)
        return response 