
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class PasswordResetCode(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	code = models.CharField(max_length=6)
	created_at = models.DateTimeField(default=timezone.now)
	used = models.BooleanField(default=False)

	def is_expired(self):
		# expire after 15 minutes
		return (timezone.now() - self.created_at).total_seconds() > 15 * 60

	def __str__(self):
		return f"{self.user.username} - {self.code}"


# Create your models here.
