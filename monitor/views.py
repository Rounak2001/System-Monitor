from django.db import transaction
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .authentication import ApiKeyAuthentication
from .models import Host, Process, SystemInfo
import threading


class SystemDataView(APIView):
    authentication_classes = [ApiKeyAuthentication]
    permission_classes = []

    def post(self, request):
        data = request.data
        system_info = data.get("system_info")
        processes = data.get("processes")
        
        if not system_info or not processes:
            return Response({"error": "Invalid data"}, status=status.HTTP_400_BAD_REQUEST)

        hostname = system_info.get("hostname")
        if not hostname:
            return Response({"error": "Hostname required"}, status=status.HTTP_400_BAD_REQUEST)

        host, created = Host.objects.get_or_create(hostname=hostname)
        snapshot_time = timezone.now().replace(microsecond=0)

        try:
            with transaction.atomic():
                # Save system information
                SystemInfo.objects.create(
                    host=host,
                    platform=system_info.get("platform", "Unknown"),
                    platform_release=system_info.get("platform_release", "Unknown"),
                    architecture=system_info.get("architecture", "Unknown"),
                    processor=system_info.get("processor", "Unknown"),
                    total_memory=system_info.get("total_memory", 0),
                    available_memory=system_info.get("available_memory", 0),
                    used_memory=system_info.get("used_memory", 0),
                    memory_percentage=system_info.get("memory_percentage", 0.0),
                    total_disk=system_info.get("total_disk", 0),
                    used_disk=system_info.get("used_disk", 0),
                    free_disk=system_info.get("free_disk", 0),
                    disk_percentage=system_info.get("disk_percentage", 0.0),
                    cpu_percentage=system_info.get("cpu_percentage", 0.0),
                    cpu_count=system_info.get("cpu_count", 1),
                    cpu_threads=system_info.get("cpu_threads", system_info.get("cpu_count", 1) * 2),
                    network_sent=system_info.get("network_sent", 0),
                    network_received=system_info.get("network_received", 0),
                    boot_time=system_info.get("boot_time", 0),
                    timestamp=snapshot_time
                )

                # Save processes with bulk create
                process_objects = []
                for proc in processes:
                    process_obj = Process(
                        pid=int(proc.get("pid", 0)),
                        name=str(proc.get("name", "Unknown"))[:255],  # Limit length
                        cpu_usage=float(proc.get("cpu_usage", 0.0)),
                        memory_usage=float(proc.get("memory_usage", 0.0)),
                        parent_pid=proc.get("parent_pid"),
                        timestamp=snapshot_time,
                        host=host
                    )
                    process_objects.append(process_obj)

                # Bulk create processes
                if process_objects:
                    Process.objects.bulk_create(process_objects, batch_size=500)
                
                # Cleanup old data in background
                cleanup_thread = threading.Thread(target=self.cleanup_old_data, args=(host,))
                cleanup_thread.daemon = True
                cleanup_thread.start()

                print(f"✓ Saved system info and {len(processes)} processes for {hostname} at {snapshot_time}")

        except Exception as e:
            print(f"✗ Error saving data: {e}")
            import traceback
            traceback.print_exc()
            return Response({"error": f"Failed to save data: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            "status": "success",
            "message": f"Saved system info and {len(processes)} processes",
            "timestamp": snapshot_time.isoformat()
        }, status=status.HTTP_201_CREATED)

    def cleanup_old_data(self, host):
        """Keep only the 10 most recent snapshots per host"""
        try:
            # Get distinct timestamps for this host, ordered by newest first
            recent_sys_timestamps = list(
                SystemInfo.objects.filter(host=host)
                .values_list('timestamp', flat=True)
                .distinct()
                .order_by('-timestamp')[:10]
            )
            
            if len(recent_sys_timestamps) >= 10:
                cutoff_time = recent_sys_timestamps[9]
                
                # Delete old system info and processes
                sys_deleted = SystemInfo.objects.filter(host=host, timestamp__lt=cutoff_time).delete()[0]
                proc_deleted = Process.objects.filter(host=host, timestamp__lt=cutoff_time).delete()
                
                if sys_deleted > 0 or proc_deleted > 0:
                    print(f"🧹 Cleaned up {sys_deleted} system records and {proc_deleted} process records for {host.hostname}")
                    
        except Exception as e:
            print(f"✗ Error during cleanup: {e}")


class HostListView(APIView):
    """Public endpoint - no authentication required"""
    permission_classes = [AllowAny]
    authentication_classes = []
    
    def get(self, request):
        hosts_data = []
        
        for host in Host.objects.all():
            latest_system = SystemInfo.objects.filter(host=host).first()
            
            if latest_system:
                process_count = Process.objects.filter(
                    host=host, 
                    timestamp=latest_system.timestamp
                ).count()
                
                hosts_data.append({
                    "hostname": host.hostname,
                    "platform": f"{latest_system.platform} {latest_system.platform_release}",
                    "architecture": latest_system.architecture,
                    "cpu_count": latest_system.cpu_count,
                    "cpu_threads": latest_system.cpu_threads,
                    "total_memory_gb": round(latest_system.total_memory / (1024**3), 1),
                    "used_memory_gb": round(latest_system.used_memory / (1024**3), 1),
                    "available_memory_gb": round(latest_system.available_memory / (1024**3), 1),
                    "total_disk_gb": round(latest_system.total_disk / (1024**3), 1),
                    "used_disk_gb": round(latest_system.used_disk / (1024**3), 1),
                    "free_disk_gb": round(latest_system.free_disk / (1024**3), 1),
                    "cpu_percentage": round(latest_system.cpu_percentage, 1),
                    "memory_percentage": round(latest_system.memory_percentage, 1),
                    "disk_percentage": round(latest_system.disk_percentage, 1),
                    "last_seen": latest_system.timestamp,
                    "process_count": process_count
                })
        
        hosts_data.sort(key=lambda x: x['hostname'])
        return Response({"hosts": hosts_data})

class HostDetailView(APIView):
    """Public endpoint - no authentication required"""
    permission_classes = [AllowAny]
    authentication_classes = []
    
    def get(self, request, hostname):
        try:
            host = Host.objects.get(hostname=hostname)
            latest_system = SystemInfo.objects.filter(host=host).first()
            
            if not latest_system:
                return Response({"error": "No system data found"}, status=status.HTTP_404_NOT_FOUND)
            
            processes = Process.objects.filter(
                host=host, 
                timestamp=latest_system.timestamp
            ).order_by('name')
            
            process_data = []
            for proc in processes:
                process_data.append({
                    "pid": proc.pid,
                    "name": proc.name,
                    "cpu_usage": proc.cpu_usage,
                    "memory_usage": proc.memory_usage,
                    "parent_pid": proc.parent_pid,
                })
            
            system_detail = {
                "hostname": host.hostname,
                "platform": f"{latest_system.platform} {latest_system.platform_release}",
                "architecture": latest_system.architecture,
                "processor": latest_system.processor,
                "cpu_count": latest_system.cpu_count,
                "cpu_threads": latest_system.cpu_threads,
                "cpu_percentage": latest_system.cpu_percentage,
                "total_memory": latest_system.total_memory,
                "used_memory": latest_system.used_memory,
                "available_memory": latest_system.available_memory,
                "memory_percentage": latest_system.memory_percentage,
                "total_disk": latest_system.total_disk,
                "used_disk": latest_system.used_disk,
                "free_disk": latest_system.free_disk,
                "disk_percentage": latest_system.disk_percentage,
                "network_sent": latest_system.network_sent,
                "network_received": latest_system.network_received,
                "boot_time": latest_system.boot_time,
                "last_updated": latest_system.timestamp,
                "processes": process_data
            }
            
            return Response(system_detail)
            
        except Host.DoesNotExist:
            return Response({"error": "Host not found"}, status=status.HTTP_404_NOT_FOUND)

class HistoricalSystemDataView(APIView):
    """Public endpoint - no authentication required"""
    permission_classes = [AllowAny]
    authentication_classes = []
    
    def get(self, request, hostname):
        try:
            host = Host.objects.get(hostname=hostname)
        except Host.DoesNotExist:
            return Response({"error": "Host not found"}, status=status.HTTP_404_NOT_FOUND)

        historical_systems = SystemInfo.objects.filter(host=host)[:10]
        
        if not historical_systems:
            return Response({"error": "No historical data found"}, status=status.HTTP_404_NOT_FOUND)

        historical_data = []
        for sys_info in historical_systems:
            process_count = Process.objects.filter(
                host=host, 
                timestamp=sys_info.timestamp
            ).count()
            
            historical_data.append({
                "timestamp": sys_info.timestamp,
                "cpu_percentage": sys_info.cpu_percentage,
                "memory_percentage": sys_info.memory_percentage,
                "disk_percentage": sys_info.disk_percentage,
                "process_count": process_count,
                "system_info": {
                    "platform": f"{sys_info.platform} {sys_info.platform_release}",
                    "cpu_count": sys_info.cpu_count,
                    "total_memory_gb": round(sys_info.total_memory / (1024**3), 1),
                    "total_disk_gb": round(sys_info.total_disk / (1024**3), 1)
                }
            })

        return Response({
            "hostname": host.hostname,
            "snapshots": historical_data
        })

from django.shortcuts import render


def process_tree_view(request):
    return render(request, 'monitor/process.html')