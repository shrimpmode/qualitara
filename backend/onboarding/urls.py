from django.urls import path
from . import views

urlpatterns = [
    path('sessions/', views.SessionListCreateView.as_view(), name='session-list-create'),
    path('sessions/<uuid:pk>/', views.SessionDetailView.as_view(), name='session-detail'),
    path('sessions/<uuid:session_id>/transitions/', views.TransitionListCreateView.as_view(), name='transition-list-create'),
]
