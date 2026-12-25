
import streamlit as st
import psutil
import time
import pandas as pd
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Infrastructure Monitoring System",
    page_icon="🖥️",
    layout="wide"
)

# ==========================================
# 2. DASHBOARD HEADER
# ==========================================

st.title("🖥️ Infrastructure Monitoring System")
st.caption("Real-Time System Resource Monitoring Dashboard")

st.divider()

# ==========================================
# 3. COLLECT SYSTEM INFORMATION
# ==========================================

cpu_usage = psutil.cpu_percent(interval=0.5)
memory = psutil.virtual_memory()
disk = psutil.disk_usage('/')

# ==========================================
# 4. SYSTEM RESOURCE OVERVIEW
# ==========================================

st.subheader("System Resource Overview")

col1, col2, col3 = st.columns(3)

col1.metric("CPU Usage", f"{cpu_usage}%")
col2.metric("Memory Usage", f"{memory.percent}%")
col3.metric("Disk Usage", f"{disk.percent}%")

st.divider()

# ==========================================
# 5. RESOURCE UTILIZATION
# ==========================================

st.subheader("📊 Resource Utilization")

st.write(f"CPU Utilization: {cpu_usage}%")
st.progress(int(cpu_usage))

st.write(f"Memory Utilization: {memory.percent}%")
st.progress(int(memory.percent))

st.write(f"Disk Utilization: {disk.percent}%")
st.progress(int(disk.percent))

st.divider()

# ==========================================
# 6. NETWORK MONITORING
# ==========================================

st.subheader("🌐 Network Monitoring")

network = psutil.net_io_counters()
current_time = time.time()

if "previous_network" not in st.session_state:
    st.session_state.previous_network = network
    st.session_state.previous_time = current_time

elapsed_time = current_time - st.session_state.previous_time

if elapsed_time > 0:
    upload_speed = (
        network.bytes_sent -
        st.session_state.previous_network.bytes_sent
    ) / elapsed_time / 1024

    download_speed = (
        network.bytes_recv -
        st.session_state.previous_network.bytes_recv
    ) / elapsed_time / 1024
else:
    upload_speed = 0
    download_speed = 0

st.session_state.previous_network = network
st.session_state.previous_time = current_time

net_col1, net_col2, net_col3, net_col4 = st.columns(4)

net_col1.metric("Upload Speed", f"{max(0, upload_speed):.2f} KB/s")
net_col2.metric("Download Speed", f"{max(0, download_speed):.2f} KB/s")

net_col3.metric(
    "Total Data Sent",
    f"{network.bytes_sent / (1024 * 1024):.2f} MB"
)

net_col4.metric(
    "Total Data Received",
    f"{network.bytes_recv / (1024 * 1024):.2f} MB"
)

st.divider()

# ==========================================
# 7. SYSTEM HEALTH OVERVIEW
# ==========================================

st.subheader("🚦 System Health Overview")


def get_status(value, warning_limit, critical_limit):

    if value >= critical_limit:
        return "🔴 Critical"

    elif value >= warning_limit:
        return "🟡 Warning"

    else:
        return "🟢 Healthy"


cpu_status = get_status(cpu_usage, 70, 80)
memory_status = get_status(memory.percent, 70, 85)
disk_status = get_status(disk.percent, 80, 90)

health_col1, health_col2, health_col3 = st.columns(3)

health_col1.metric("CPU Health", cpu_status)
health_col2.metric("Memory Health", memory_status)
health_col3.metric("Disk Health", disk_status)

if (
    cpu_usage >= 80
    or memory.percent >= 85
    or disk.percent >= 90
):
    st.error("ATTENTION REQUIRED - Critical Resource Usage Detected")

elif (
    cpu_usage >= 70
    or memory.percent >= 70
    or disk.percent >= 80
):
    st.warning("WARNING - Resource Usage Is Increasing")

else:
    st.success("HEALTHY - All Resources Operating Normally")

st.divider()

# ==========================================
# 8. TOP 5 MEMORY-CONSUMING PROCESSES
# ==========================================

st.subheader("📋 Top 5 Memory-Consuming Processes")

processes = []

for process in psutil.process_iter(['pid', 'name']):

    try:
        process_memory = (
            process.memory_info().rss / (1024 * 1024)
        )

        processes.append({
            "PID": process.info['pid'],
            "Process Name": process.info['name'],
            "Memory Usage (MB)": round(process_memory, 2)
        })

    except (
        psutil.NoSuchProcess,
        psutil.AccessDenied,
        psutil.ZombieProcess
    ):
        continue

processes.sort(
    key=lambda x: x["Memory Usage (MB)"],
    reverse=True
)

st.dataframe(
    processes[:5],
    use_container_width=True,
    hide_index=True
)

st.divider()

# ==========================================
# 9. RESOURCE USAGE HISTORY
# ==========================================

st.subheader("📈 Resource Usage History")

if "history" not in st.session_state:
    st.session_state.history = []

reading_time = datetime.now().strftime("%H:%M:%S")

st.session_state.history.append({
    "Time": reading_time,
    "CPU": cpu_usage,
    "Memory": memory.percent,
    "Disk": disk.percent
})

# Keep latest 30 readings

st.session_state.history = st.session_state.history[-30:]

history_df = pd.DataFrame(st.session_state.history)

st.line_chart(
    history_df.set_index("Time")[["CPU", "Memory", "Disk"]],
    y_label="Usage (%)"
)

st.divider()

# ==========================================
# 10. DASHBOARD FOOTER
# ==========================================

st.caption(
    f"Last Updated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
)

st.caption("Automatic Refresh Interval: 5 Seconds")

time.sleep(5)
st.rerun()
