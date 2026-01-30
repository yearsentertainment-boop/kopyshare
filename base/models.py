
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import uuid

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    ip_address = models.GenericIPAddressField()

    def __str__(self):
        return self.full_name

class File(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    file = models.FileField(upload_to="uploads/")
    name = models.CharField(max_length=255)
    path = models.TextField()
    request_code = models.CharField(max_length=6, unique=True, default=lambda: str(uuid.uuid4().int)[:6])
    created_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()

    def __str__(self):
        return self.name

class DownloadLog(models.Model):
    file = models.ForeignKey(File, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField()

    def __str__(self):
        return f"{self.file.name} downloaded at {self.timestamp}"
    

def default_expiry():
    return timezone.now() + timedelta(minutes=60)

class File(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    file = models.FileField(upload_to='files')
    name = models.CharField(max_length=250)
    path = models.CharField(max_length=500, null=True, blank=True)
    request_code = models.CharField(max_length=6, null=True, unique=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expiration_time = models.DateTimeField(default=default_expiry, db_index=True)

    def is_expired(self):
        return timezone.now() > self.expiration_time

    def __str__(self):
        return f"{self.name} ({self.request_code})"

class DownloadLog(models.Model):
    file = models.ForeignKey(File, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"Downloaded: {self.file.name} at {self.timestamp}"


def generate_request_code():
    return str(uuid.uuid4().int)[:6]
