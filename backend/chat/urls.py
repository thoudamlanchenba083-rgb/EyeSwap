from django.urls import path

from .views import Conversations, Messages

urlpatterns = [
    path('conversations/', Conversations.as_view()),
    path('conversations/<int:pk>/messages/', Messages.as_view()),
]
