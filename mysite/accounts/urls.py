from django.urls import path
from .views import signup, password_reset_request, password_reset_verify, user_login, admin_login, login_choice


urlpatterns = [
	path('signup/', signup),
	path('password-reset/', password_reset_request, name='password_reset_request'),
	path('password-reset/verify/', password_reset_verify, name='password_reset_verify'),
	path('user-login/', user_login, name='user_login'),
	path('admin-login/', admin_login, name='admin_login'),
	path('login-choice/', login_choice, name='login_choice'),
]
