from django.db import models
from django.contrib.auth.models import User


class Event(models.Model):
	title = models.CharField(max_length=200)
	description = models.TextField()
	date = models.DateField()
	time = models.TimeField()
	location = models.CharField(max_length=200)
	created_by = models.ForeignKey(User, on_delete=models.CASCADE)

	def __str__(self):
		return self.title


class Registration(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	event = models.ForeignKey(Event, on_delete=models.CASCADE)
	name = models.CharField(max_length=200, default='')
	age = models.IntegerField(default=0)
	mobile = models.CharField(max_length=20, default='')
	email = models.EmailField(default='')
	registered_at = models.DateTimeField(null=True, blank=True)

	def __str__(self):
		return f"{self.name} - {self.event.title}"
# Create your models here.
