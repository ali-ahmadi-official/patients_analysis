from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import main, custom_login_view, CustomUserListView, CustomUserCreateView, CustomUserUpdateView, CustomUserDeleteView

urlpatterns = [
    path('', main, name='main'),
    path('login/', custom_login_view, name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('users/', CustomUserListView.as_view(), name='user_list'),
    path('users/create/', CustomUserCreateView.as_view(), name='user_create'),
    path('users/<int:pk>/update/', CustomUserUpdateView.as_view(), name='user_update'),
    path('users/<int:pk>/delete/', CustomUserDeleteView.as_view(), name='user_delete'),
]