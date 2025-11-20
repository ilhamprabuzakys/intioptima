from django.urls import path, include
from rest_framework import routers

from . import api
from . import views

router = routers.DefaultRouter()
router.register("dokumen", api.dokumenViewSet)
router.register("profile", api.profileViewSet)
router.register("cuti", api.cutiViewSet)
router.register("pengumuman", api.pengumumanViewSet)
router.register("portal", api.portalViewSet)
router.register("katalog", api.katalogViewSet)
router.register("clients", api.clientViewSet)
router.register("roles", api.roleViewSet)
router.register("users", api.userViewSet)

urlpatterns = (
    path("api/v1/", include(router.urls)),
    path('api/v1/convert/word2pdf/', views.word2pdf, name='word2pdf'),
    # path("api/v1/public/service/ask", views.ask_service, name="ask_service"),
)
