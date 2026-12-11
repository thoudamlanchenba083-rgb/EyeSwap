from django.urls import path

from . import views

urlpatterns = [
    path('listings/', views.ListingListCreate.as_view()),
    path('listings/mine/', views.MyListings.as_view()),
    path('listings/<int:pk>/', views.ListingDetail.as_view()),
]
