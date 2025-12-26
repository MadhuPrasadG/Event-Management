from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.http import HttpResponse
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template import loader
from django.conf import settings
from .models import PasswordResetCode
import random
from django.utils import timezone


def login_choice(request):
    """Login choice page to select between user and admin"""
    return render(request, 'registration/login_choice.html')


def user_login(request):
    """Login page for regular users/customers"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            next_page = request.GET.get('next', '/')
            return redirect(next_page)
        else:
            return render(request, 'registration/user_login.html', {
                'error': 'Invalid username or password.'
            })
    
    return render(request, 'registration/user_login.html')


def admin_login(request):
    """Login page for admins"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_staff:
                login(request, user)
                next_page = request.GET.get('next', '/admin/')
                return redirect(next_page)
            else:
                return render(request, 'registration/admin_login.html', {
                    'error': 'This account is not an admin account. Please contact the administrator.'
                })
        else:
            return render(request, 'registration/admin_login.html', {
                'error': 'Invalid username or password.'
            })
    
    return render(request, 'registration/admin_login.html')


def password_reset_request(request):
    """Request a password reset code sent to the user's email."""
    if request.method == 'POST':
        identifier = request.POST.get('identifier')
        # allow username or email
        try:
            user = User.objects.filter(username=identifier).first() or User.objects.filter(email=identifier).first()
        except Exception:
            user = None

        if not user:
            return render(request, 'registration/password_reset_request.html', {'error': 'No user found with that username/email.'})

        # generate 6-digit code
        code = f"{random.randint(0, 999999):06d}"
        prc = PasswordResetCode.objects.create(user=user, code=code)

        subject = 'Your password reset code'
        from_email = settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'no-reply@example.com'
        recipient = [user.email] if user.email else []

        # Render email templates (text and HTML)
        context = {
            'user': user,
            'code': code,
            'expiry_minutes': 15,
        }

        text_body = loader.render_to_string('emails/password_reset.txt', context)
        html_body = loader.render_to_string('emails/password_reset.html', context)

        if recipient:
            try:
                msg = EmailMultiAlternatives(subject, text_body, from_email, recipient)
                msg.attach_alternative(html_body, "text/html")
                msg.send()
            except Exception:
                # fallback to console send_mail or silent failure
                try:
                    send_mail(subject, text_body, from_email, recipient)
                except Exception:
                    pass

        # Show page telling user to check email
        return render(request, 'registration/password_reset_sent.html', {'email': user.email})

    return render(request, 'registration/password_reset_request.html')


def password_reset_verify(request):
    """Verify the code and set a new password."""
    if request.method == 'POST':
        username = request.POST.get('username')
        code = request.POST.get('code')
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return render(request, 'registration/password_reset_verify.html', {'error': 'Invalid username.'})

        prc = PasswordResetCode.objects.filter(user=user, code=code, used=False).order_by('-created_at').first()
        if not prc or prc.is_expired():
            return render(request, 'registration/password_reset_verify.html', {'error': 'Invalid or expired code.'})

        # set password
        user.set_password(password)
        user.save()
        prc.used = True
        prc.save()

        return render(request, 'registration/password_reset_done.html')

    return render(request, 'registration/password_reset_verify.html')


def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username and password:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    password=password
                )
                return redirect('/login/')
            else:
                return render(
                    request,
                    'accounts/signup.html',
                    {'error': 'Username already exists'}
                )

    return render(request, 'accounts/signup.html')


# Create your views here.
