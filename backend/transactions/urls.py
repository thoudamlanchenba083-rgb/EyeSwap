from django.urls import path

from .views import Orders, Requests

urlpatterns = [
    path('requests/', Requests.as_view()),
    path('requests/<int:pk>/respond/', Requests.as_view()),
    path('orders/', Orders.as_view()),
    path('orders/<int:pk>/status/', Orders.as_view()),
]
