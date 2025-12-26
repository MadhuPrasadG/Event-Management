from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.core.mail import EmailMultiAlternatives
from django.template import loader
from django.conf import settings
from .models import Event, Registration
from .forms import RegistrationForm


@login_required
def event_list(request):
    events = Event.objects.all()
    return render(request, 'events/event_list.html', {'events': events})


@login_required
def add_event(request):
    # Only staff/admin can add events
    if not request.user.is_staff:
        return HttpResponseForbidden("You do not have permission to add events. Only admins can add events.")
    
    if request.method == 'POST':
        Event.objects.create(
            title=request.POST['title'],
            description=request.POST['description'],
            date=request.POST['date'],
            time=request.POST['time'],
            location=request.POST['location'],
            created_by=request.user
        )
        return redirect('/')
    return render(request, 'events/add_event.html')


@login_required
def register_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            # Check if already registered with same email
            if Registration.objects.filter(event=event, email=form.cleaned_data['email']).exists():
                form.add_error(None, 'This email is already registered for this event.')
                return render(request, 'events/register_event.html', {'form': form, 'event': event})
            
            # Create registration
            registration = form.save(commit=False)
            registration.user = request.user
            registration.event = event
            registration.save()
            
            # Send confirmation email
            subject = f'Event Registration Confirmation - {event.title}'
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = registration.email
            
            context = {
                'name': registration.name,
                'event': event,
                'registration': registration,
            }
            
            text_body = loader.render_to_string('emails/registration_confirmation.txt', context)
            html_body = loader.render_to_string('emails/registration_confirmation.html', context)
            
            try:
                msg = EmailMultiAlternatives(subject, text_body, from_email, [to_email])
                msg.attach_alternative(html_body, "text/html")
                msg.send()
            except Exception as e:
                # Log error but still allow registration
                print(f"Error sending email: {e}")
            
            return render(request, 'events/registration_success.html', {'event': event, 'registration': registration})
    else:
        form = RegistrationForm()
    
    return render(request, 'events/register_event.html', {'form': form, 'event': event})


@login_required
def registered_events(request):
    """Display list of events the user has registered for"""
    registrations = Registration.objects.filter(user=request.user).select_related('event')
    return render(request, 'events/registered_events.html', {'registrations': registrations})


@login_required
def delete_registration(request, registration_id):
    """Delete a registration"""
    registration = get_object_or_404(Registration, id=registration_id, user=request.user)
    event_title = registration.event.title
    
    if request.method == 'POST':
        registration.delete()
        return render(request, 'events/registration_deleted.html', {'event_title': event_title})
    
    return render(request, 'events/confirm_delete_registration.html', {'registration': registration})


# Create your views here.
