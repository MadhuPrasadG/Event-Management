"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import os
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from accounts.views import user_login, login_choice


# Admin site moved to a secret path to avoid exposing it publicly.
# The path is read from the ADMIN_URL env var so it can be rotated without
# changing code. Default kept for backwards compatibility.
admin_path = os.environ.get('ADMIN_URL', 'manage-7f3c2b9a4d')

urlpatterns = [
    path(f'{admin_path}/', admin.site.urls),
    path('', include('events.urls')),
    path('', include('accounts.urls')),
    path('login/', login_choice, name='login_choice'),
    path('user-login/', user_login, name='user_login'),
    path('logout/', auth_views.LogoutView.as_view()),
]
