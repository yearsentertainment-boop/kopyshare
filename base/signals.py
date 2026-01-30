import random
from .models import File
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.contrib.auth.models import User
from .models import UserProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(
            user=instance,
            first_name=instance.first_name,
            email=instance.email
        )

def generate_unique_code():
    while True:
        code = ''.join(random.choices('0123456789', k=6))
        if not File.objects.filter(request_code=code).exists():
            return code

@receiver(post_save, sender=File)
def create_request_code(sender, instance, created, **kwargs):
    if created and not instance.request_code:
        instance.request_code = generate_unique_code()
        instance.save()
