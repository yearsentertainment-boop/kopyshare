from .models import File
from celery import shared_task
from django.utils import timezone
import os

@shared_task
def removeFile():
    expired_files = File.objects.filter(expiration_time__lte=timezone.now())
    for file_obj in expired_files:
        try:
            if os.path.exists(file_obj.path):
                os.remove(file_obj.path)
        except Exception as e:
            print(f"Error removing file: {e}")
    expired_files.delete()

