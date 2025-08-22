from django.contrib import admin
from .models import Host, SystemInfo, Process

@admin.register(Host)
class HostAdmin(admin.ModelAdmin):
    list_display = ['hostname', 'created_at']
    search_fields = ['hostname']

@admin.register(SystemInfo)
class SystemInfoAdmin(admin.ModelAdmin):
    list_display = ['host', 'platform', 'cpu_percentage', 'memory_percentage', 'timestamp']
    list_filter = ['platform', 'timestamp']
    search_fields = ['host__hostname']

@admin.register(Process)
class ProcessAdmin(admin.ModelAdmin):
    list_display = ['host', 'name', 'pid', 'cpu_usage', 'memory_usage', 'timestamp']
    list_filter = ['host', 'timestamp']
    search_fields = ['name', 'host__hostname']
