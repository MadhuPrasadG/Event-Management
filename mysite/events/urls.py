from django.urls import path
from .views import event_list, add_event, register_event, registered_events, delete_registration


urlpatterns = [
path('', event_list),
path('add/', add_event),
path('register/<int:event_id>/', register_event),
path('my-registrations/', registered_events, name='registered_events'),
path('delete-registration/<int:registration_id>/', delete_registration, name='delete_registration'),
]