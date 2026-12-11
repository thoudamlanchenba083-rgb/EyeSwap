from django.urls import path
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView

from . import views


class LoginView(TokenObtainPairView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'


urlpatterns = [
    path('auth/register/', views.RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),
    path('auth/me/', views.MeView.as_view()),
    path('cities/', views.CityList.as_view()),
]
