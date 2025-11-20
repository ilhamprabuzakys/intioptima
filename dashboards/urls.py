from django.urls import path
from django.conf import settings
from dashboards.views import BaseDashboardsView

from . import views

app_name = 'dashboards'

urlpatterns = [
    path('', views.DashboardView.as_view(template_name='pages/dashboards/index.html'), name='index', kwargs={'title': 'Dashboard'}),
    path('error', BaseDashboardsView.as_view(template_name='non-exist-file.html'), name='error'),
    path('pengajuan', views.PengajuanView.as_view(template_name='pages/dashboards/pengajuan/pengajuan.html'),name='pengajuan', kwargs={'title': 'Pengajuan'}),
    path('pengumuman', BaseDashboardsView.as_view(template_name='pages/dashboards/pengumuman/pengumuman.html'),name='pengumuman', kwargs={'title': 'Pengumuman'}),
    path('e-katalog', BaseDashboardsView.as_view(template_name='pages/dashboards/e-katalog/katalog.html'),name='e_katalog', kwargs={'title': 'E-Katalog'}),
    path('giat-perusahaan', BaseDashboardsView.as_view(template_name='pages/dashboards/portal/portal.html'),name='giat_perusahaan', kwargs={'title': 'Giat Perusahaan'}),
    path('dokumen', BaseDashboardsView.as_view(template_name='pages/dashboards/dokumen/dokumen.html'),name='dokumen', kwargs={'title': 'Manajemen Dokumen'}),
    path('clients', BaseDashboardsView.as_view(template_name='pages/dashboards/clients/clients.html'),name='clients', kwargs={'title': 'Daftar Klien'}),
    path('users', views.BaseDashboardsView.as_view(template_name='pages/dashboards/users/users.html'), name='users', kwargs={'title': 'Daftar User'}),
    path('profile', views.ProfileView.as_view(template_name='pages/dashboards/profile/profile.html'), name='profile', kwargs={'title': 'Profil Saya'}),
    path('settings', views.ProfileView.as_view(template_name='pages/dashboards/settings/settings.html'), name='settings', kwargs={'title': 'Settings'}),
]
