from django.urls import path

from . import views

urlpatterns = [
    path('donation-partners/', views.Partners.as_view()),
    path('donations/', views.Donations.as_view()),
    path('impact/', views.Impact.as_view()),
    path('reports/', views.Reports.as_view()),
    path('reviews/', views.Reviews.as_view()),
    path('listings/<int:pk>/trust/', views.Trust.as_view()),
    path('saved-searches/', views.SavedSearches.as_view()),
    path('saved-searches/<int:pk>/', views.SavedSearches.as_view()),
    path('notifications/', views.Notifications.as_view()),
    path('wishlist/', views.WishlistView.as_view()),
    path('wishlist/<int:pk>/', views.WishlistView.as_view()),
]
