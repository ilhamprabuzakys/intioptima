from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.views.i18n import set_language
from _keenthemes.views import SystemView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('set-language/', set_language, name='set_language'),
    path('d/', include('dashboards.urls')), # LOGGED IN
    path('', include('core.urls')), # API 
    path('', include('landing.urls')), # API 
    path('', include('auth.urls')), # AUTHENTICATION

]

handler404 = SystemView.as_view(
    template_name='pages/system/not-found.html', status=404)
handler500 = SystemView.as_view(
    template_name='pages/system/error.html', status=500)


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
