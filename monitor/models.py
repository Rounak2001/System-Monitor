from django.db import models

class Host(models.Model):
    hostname = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.hostname

class SystemInfo(models.Model):
    host = models.ForeignKey(Host, on_delete=models.CASCADE)
    platform = models.CharField(max_length=100)
    platform_release = models.CharField(max_length=100)
    architecture = models.CharField(max_length=50)
    processor = models.TextField()
    total_memory = models.BigIntegerField()
    available_memory = models.BigIntegerField()
    used_memory = models.BigIntegerField()
    memory_percentage = models.FloatField()
    total_disk = models.BigIntegerField()
    used_disk = models.BigIntegerField()
    free_disk = models.BigIntegerField()
    disk_percentage = models.FloatField()
    cpu_percentage = models.FloatField()
    cpu_count = models.IntegerField()
    cpu_threads = models.IntegerField(default=0)
    network_sent = models.BigIntegerField()
    network_received = models.BigIntegerField()
    boot_time = models.FloatField()
    timestamp = models.DateTimeField()

    class Meta:
        ordering = ['-timestamp']

class Process(models.Model):
    host = models.ForeignKey(Host, on_delete=models.CASCADE)
    pid = models.IntegerField()
    name = models.CharField(max_length=255)
    cpu_usage = models.FloatField()
    memory_usage = models.FloatField()
    parent_pid = models.IntegerField(null=True, blank=True)
    timestamp = models.DateTimeField()

    class Meta:
        ordering = ['-timestamp', 'name']
