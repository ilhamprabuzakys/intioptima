from django.urls import path
from django.conf import settings

from . import views

app_name = 'landing'

urlpatterns = [
    path('', views.BaseLandingView.as_view(template_name="pages/landing/index/index.html"), {'title': 'Home'}, name='index'),
    path('portfolio', views.BaseLandingView.as_view(template_name="pages/landing/portfolio.html"), {'title': 'Products'}, name='portofolio'),
    path('giat-perusahaan', views.BaseLandingView.as_view(template_name="pages/landing/giat_perusahaan.html"), {'title': 'Giat Perusahaan'}, name='giat_perusahaan'),
    path('portal', views.BaseLandingOldView.as_view(template_name="pages/landing/portal/portal.html"), {'title': 'Portal'}, name='portal'),
    path('portal/<int:pk>', views.BaseLandingOldView.as_view(template_name="pages/landing/portal/portal_detail.html"), {'title': 'Portal'}, name='portal_detail'),
    path('katalog', views.BaseLandingView.as_view(template_name="pages/landing/katalog.html"), {'title': 'Katalog'}, name='katalog'),
    path('survei', views.BaseLandingOldView.as_view(template_name="pages/landing/survei.html"), {'title': 'Survei'}, name='survei'),
    path('about', views.BaseLandingView.as_view(template_name="pages/landing/about.html"), {'title': 'About'}, name='about'),
    # path('about', views.BaseLandingView.as_view(template_name="pages/landing/about2.html"), {'title': 'About'}, name='about2'),
    path('public/service', views.BaseLandingView.as_view(template_name="pages/landing/public_service.html"), {'title': 'Public Service'}, name='public_service'),
]
