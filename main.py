
import psutil
import time
from datetime import datetime

print("=" * 50)
print("       INFRASTRUCTURE MONITORING SYSTEM")
print("=" * 50)

# Threshold values
CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 90

# Initialize network counters
previous_network = psutil.net_io_counters()
previous_time = time.time()

print("\nStarting System Monitoring...\n")

def show_top_processes():
    processes = []

    for process in psutil.process_iter(['pid', 'name']):
        try:
            memory = process.memory_info().rss / (1024 * 1024)

            processes.append({
                'pid': process.info['pid'],
                'name': process.info['name'],
                'memory': memory
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Sort processes by memory usage (highest first)
    processes.sort(key=lambda x: x['memory'], reverse=True)

    print("\nTOP 5 MEMORY-CONSUMING PROCESSES")
    print("--------------------------------")

    for process in processes[:5]:
        print(
            f"PID: {process['pid']} | "
            f"Name: {process['name']} | "
            f"Memory: {process['memory']:.2f} MB"
        )


try:
    while True:
        show_top_processes()

        # Collect system information
        cpu_usage = psutil.cpu_percent(interval=1)
        memory_usage = psutil.virtual_memory().percent
        disk_usage = psutil.disk_usage('/').percent

        # Network monitoring
        current_network = psutil.net_io_counters()
        current_time_seconds = time.time()

        time_difference = current_time_seconds - previous_time

        upload_speed = (
            current_network.bytes_sent - previous_network.bytes_sent
        ) / time_difference / 1024

        download_speed = (
            current_network.bytes_recv - previous_network.bytes_recv
        ) / time_difference / 1024

        previous_network = current_network
        previous_time = current_time_seconds

        # Display information
        print("\n" + "-" * 50)
        print("Time:", datetime.now().strftime("%H:%M:%S"))
        print("-" * 50)

        print(f"CPU Usage: {cpu_usage}%")
        print(f"Memory Usage: {memory_usage}%")
        print(f"Disk Usage: {disk_usage}%")
        print(f"Upload Speed: {upload_speed:.2f} KB/s")
        print(f"Download Speed: {download_speed:.2f} KB/s")

        # Check CPU
        if cpu_usage > CPU_THRESHOLD:
            print("WARNING: High CPU Usage!")

        # Check Memory
        if memory_usage > MEMORY_THRESHOLD:
            print("WARNING: High Memory Usage!")

        # Check Disk
        if disk_usage > DISK_THRESHOLD:
            print("WARNING: Low Disk Space!")

        # Overall system health
        if (cpu_usage > CPU_THRESHOLD or
            memory_usage > MEMORY_THRESHOLD or
            disk_usage > DISK_THRESHOLD):

            print("\nSYSTEM STATUS: ATTENTION REQUIRED")

        else:
            print("\nSYSTEM STATUS: HEALTHY")

        print("-" * 50)

        time.sleep(1)

except KeyboardInterrupt:
    print("\nMonitoring stopped by user.")
