from django.urls import path
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('roles/', views.RoleManagementView.as_view(), name='role-management'),
    path('roles/<int:pk>/edit/', views.UserRoleUpdateView.as_view(), name='role-edit'),
]