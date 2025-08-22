import time
import requests
import json
import psutil
import socket
import platform
import shutil
import os

# Configuration
BACKEND_URL = "http://127.0.0.1:8000/api/system-data/"
API_KEY = "rounak-patel"
INTERVAL_MINUTES = 10

def get_cpu_threads():
    """Get number of CPU threads"""
    try:
        # Try to get logical CPU count (includes hyperthreading)
        logical_cpus = psutil.cpu_count(logical=True)
        physical_cpus = psutil.cpu_count(logical=False)
        return logical_cpus if logical_cpus else physical_cpus * 2
    except:
        return psutil.cpu_count() * 2  # Fallback estimation

def get_disk_usage():
    """Get disk usage for the primary disk"""
    try:
        if platform.system() == "Windows":
            # Use C: drive on Windows
            return shutil.disk_usage("C:\\")
        else:
            # Use root filesystem on Linux/Mac
            return shutil.disk_usage("/")
    except:
        # Fallback for any errors
        return (0, 0, 0)  # total, used, free

def collect_system_info():
    """Collect comprehensive system information"""
    hostname = socket.gethostname()
    
    # Get memory info
    memory = psutil.virtual_memory()
    
    # Get disk usage
    disk_total, disk_used, disk_free = get_disk_usage()
    disk_percentage = round((disk_used / disk_total) * 100, 1) if disk_total > 0 else 0.0
    
    # Get CPU info with proper interval
    cpu_percent = psutil.cpu_percent(interval=1)
    
    # Get network info
    try:
        network_info = psutil.net_io_counters()
        network_sent = network_info.bytes_sent
        network_received = network_info.bytes_recv
    except:
        network_sent = 0
        network_received = 0
    
    # Get boot time
    try:
        boot_time = psutil.boot_time()
    except:
        boot_time = 0
    
    # Get platform info
    try:
        processor_info = platform.processor()
        if not processor_info or processor_info.strip() == "":
            # Fallback for systems where processor() returns empty
            processor_info = f"{platform.machine()} processor"
    except:
        processor_info = "Unknown processor"
    
    system_info = {
        "hostname": hostname,
        "platform": platform.system(),
        "platform_release": platform.release(),
        "architecture": platform.machine(),
        "processor": processor_info,
        "total_memory": memory.total,
        "available_memory": memory.available,
        "used_memory": memory.used,
        "memory_percentage": round(memory.percent, 1),
        "total_disk": disk_total,
        "used_disk": disk_used,
        "free_disk": disk_free,
        "disk_percentage": disk_percentage,
        "cpu_percentage": round(cpu_percent, 1),
        "cpu_count": psutil.cpu_count(logical=False) or 1,  # Physical cores
        "cpu_threads": get_cpu_threads(),  # Logical processors
        "network_sent": network_sent,
        "network_received": network_received,
        "boot_time": boot_time,
        "timestamp": time.time()
    }
    
    return system_info

def collect_process_data():
    """Collect detailed process information"""
    processes = []
    
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'ppid']):
        try:
            info = proc.info
            
            # Skip system processes with PID 0 or invalid data
            if info['pid'] == 0:
                continue
                
            processes.append({
                "pid": info['pid'],
                "name": info['name'] or "Unknown Process",
                "cpu_usage": round(info['cpu_percent'] or 0.0, 1),
                "memory_usage": round(info['memory_percent'] or 0.0, 1),
                "parent_pid": info['ppid'] if info['ppid'] != info['pid'] else None
            })
            
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, AttributeError):
            # Skip processes that can't be accessed or no longer exist
            continue
        except Exception as e:
            # Log unexpected errors but continue
            print(f"Warning: Error collecting data for process: {e}")
            continue
    
    return processes

def send_to_backend(system_info, processes):
    """Send collected data to Django backend"""
    try:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Api-Key {API_KEY}'
        }
        
        data = {
            "system_info": system_info,
            "processes": processes
        }
        
        response = requests.post(
            BACKEND_URL, 
            headers=headers, 
            data=json.dumps(data), 
            timeout=30
        )
        
        if response.status_code == 201:
            print(f"✓ Successfully sent system info and {len(processes)} processes at {time.strftime('%Y-%m-%d %H:%M:%S')}")
            return True
        else:
            print(f"✗ Error: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("✗ Request timeout - server may be slow")
        return False
    except requests.exceptions.ConnectionError:
        print("✗ Connection error - check if backend server is running")
        return False
    except requests.exceptions.RequestException as e:
        print(f"✗ Network error: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def display_system_summary(system_info):
    """Display a summary of collected system info"""
    print(f"\n📊 System Summary for {system_info['hostname']}:")
    print(f"   OS: {system_info['platform']} {system_info['platform_release']}")
    print(f"   CPU: {system_info['cpu_count']} cores, {system_info['cpu_threads']} threads ({system_info['cpu_percentage']}%)")
    print(f"   RAM: {system_info['memory_percentage']}% used ({round(system_info['used_memory']/(1024**3), 1)}GB / {round(system_info['total_memory']/(1024**3), 1)}GB)")
    print(f"   Disk: {system_info['disk_percentage']}% used ({round(system_info['used_disk']/(1024**3), 1)}GB / {round(system_info['total_disk']/(1024**3), 1)}GB)")

def main():
    """Main agent loop"""
    print("=" * 60)
    print("🖥️  Enhanced System Monitor Agent")
    print("=" * 60)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"Collection Interval: {INTERVAL_MINUTES} seconds")
    print(f"Agent will collect system info + processes every {INTERVAL_MINUTES} seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    # Initial data collection
    print("\n🔄 Performing initial system scan...")
    
    while True:
        try:
            start_time = time.time()
            
            # Collect system information
            print("📋 Collecting system information...")
            system_info = collect_system_info()
            
            # Collect process data
            print("⚙️  Collecting process information...")
            processes = collect_process_data()
            
            # Display summary
            display_system_summary(system_info)
            print(f"   Processes: {len(processes)} running")
            
            # Send to backend
            print(f"\n📡 Sending data to backend...")
            success = send_to_backend(system_info, processes)
            
            if success:
                print(f"✅ Data transmission completed successfully!")
            else:
                print(f"❌ Data transmission failed - will retry next cycle")
            
            # Calculate time taken
            elapsed = round(time.time() - start_time, 2)
            print(f"⏱️  Collection completed in {elapsed} seconds")
            
            # Wait for next collection
            print(f"\n💤 Waiting {INTERVAL_MINUTES} seconds until next collection...")
            print(f"   Next collection at: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time() + INTERVAL_MINUTES * 60))}")
            print("-" * 60)
            
            time.sleep(10)
            
        except KeyboardInterrupt:
            print("\n\n🛑 Agent stopped by user")
            print("Thanks for using System Monitor Agent!")
            break
            
        except Exception as e:
            print(f"\n❌ Unexpected error in main loop: {e}")
            print("🔄 Retrying in 1 minute...")
            time.sleep(60)

if __name__ == "__main__":
    main()
