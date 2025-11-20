from django.shortcuts import render
from django.views.generic import TemplateView

from _keenthemes import KTLayout
from _keenthemes.libs.theme import KTTheme

class BaseLandingOldView(TemplateView):
    template_name = 'pages/landing/Landing.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context = KTLayout.init(context)
        # KTTheme.addVendors(['amcharts', 'amcharts-maps', 'amcharts-stock'])
        return context

class BaseLandingView(TemplateView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context = KTLayout.init(context)
        context.update({
            'layout': KTTheme.setLayout('landing.html', context),
        })
        # KTTheme.addVendors(['amcharts', 'amcharts-maps', 'amcharts-stock'])
        return context

class LandingView(BaseLandingView):
    template_name = 'pages/landing/Landing.html'

class PortofolioView(BaseLandingView):
    template_name = 'pages/portofolio/portofolio.html'

class PortalView(BaseLandingView):
    template_name = 'pages/portal/portal.html'

class KatalogView(BaseLandingView):
    template_name = 'pages/katalog/katalog.html'

class SurveiView(BaseLandingView):
    template_name = 'pages/survei/survei.html'

class AboutView(BaseLandingView):
    template_name = 'pages/about/about.html'