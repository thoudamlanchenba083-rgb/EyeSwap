from django.urls import path

from . import views

urlpatterns = [
    path('my-prescription/', views.MyPrescriptionView.as_view()),
    path('matches/', views.MatchesView.as_view()),
]
