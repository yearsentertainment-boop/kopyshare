# base/admin.py
from django.contrib import admin
from .models import File, DownloadLog, UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'email', 'ip_address')  # These must exist in model!
    search_fields = ('user__username', 'email')

@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ('name', 'request_code', 'created_at', 'user', 'ip_address')
    list_filter = ('created_at', 'user')
    search_fields = ('name', 'request_code')

@admin.register(DownloadLog)
class DownloadLogAdmin(admin.ModelAdmin):
    list_display = ('file', 'timestamp', 'ip_address')
    list_filter = ('timestamp',)
    search_fields = ('file__name', 'ip_address')
