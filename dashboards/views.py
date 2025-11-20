from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.shortcuts import render
from django.template.defaultfilters import first
from django.views.generic import TemplateView
from django.http import HttpResponse
from django.conf import settings
from django.urls import resolve
from _keenthemes.__init__ import KTLayout
from _keenthemes.libs.theme import KTTheme
from pprint import pprint

from core.models import profile

# from core.models import karyawan


class BaseDashboardsView(LoginRequiredMixin, TemplateView):
    template_name = 'pages/dashboards/index.html'

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get a context
        context = super().get_context_data(**kwargs)

        """
        # Example to get page name. Refer to dashboards/urls.py file.
        url_name = resolve(self.request.path_info).url_name

        if url_name == 'dashboard-2':
            # Example to override settings at the runtime
            settings.KT_THEME_DIRECTION = 'rtl'
        else:
            settings.KT_THEME_DIRECTION = 'ltr'
        """

        # A function to init the global layout. It is defined in _keenthemes/__init__.py file
        context = KTLayout.init(context)

        # Include vendors and javascript files for dashboard widgets
        # KTTheme.addVendors(['amcharts', 'amcharts-maps', 'amcharts-stock'])

        return context


class DashboardView(BaseDashboardsView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Dashboard'
        return context


class ProfileView(BaseDashboardsView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # user = User.objects.create_user(username='admin', email='admin@intioptima.com', password='password', first_name='Admin')
        # karyawanb = karyawan.objects.get(user=User.objects.get(username='admin'))
        # karyawanb.role = 'admin'
        # karyawanb.save()

        return context


class PengajuanView(BaseDashboardsView):
    template_name = 'pages/pengajuan/pengajuan.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['daftar_karyawan'] = profile.objects.all().exclude(
            role=5)

        return context
