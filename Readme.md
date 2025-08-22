# System Monitor Dashboard

A comprehensive real-time system monitoring solution that collects system metrics from multiple computers and displays them in an intuitive web dashboard. Monitor CPU, memory, disk usage, and running processes across your network from a centralized interface.

**Dashboard** consists of three main components:

1. **🤖 Python Agent** - Collects system information (CPU, RAM, disk, processes) every 10 minutes
2. **🔧 Django Backend** - REST API that receives and stores system data
3. **🌐 Frontend Dashboard** - Interactive web interface to view and analyze system data

### Key Features
- **Real-time System Monitoring**: CPU, memory, and disk usage tracking
- **Process Management**: View running processes with expandable/collapsible tree structure
- **Multi-System Support**: Monitor multiple computers from one dashboard
- **Historical Data**: Track system performance over time with last 10 snapshots
- **Cross-Platform Agent**: Works on Windows, Linux, and macOS
- **Ready-to-Use EXE**: Pre-compiled Windows executable included

***

## 🚀 Quick Setup Guide

### Prerequisites
- Python 3.8 or higher
- Web browser (Chrome, Firefox, Safari, Edge)

### 1. Setup Django Backend

```bash
# Clone repository
git clone https://github.com/Rounak2001/System-Monitor.git


# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py migrate

# Start Django server
python manage.py runserver
```

**Backend will run at:** `http://localhost:8000`

### 2. Configure and Run Agent

**Option A: Run Python Agent**
```bash
# Edit agent configuration (optional)
# Change BACKEND_URL and API_KEY in agent.py if needed

# Run agent
python agent.py
```

**Option B: Use Pre-compiled EXE (Windows)**
1. Download `SystemMonitorAgent.exe` from this repository
2. Create `config.json` in the same directory:
```json
{
  "backend_url": "http://localhost:8000/api/system-data/",
  "api_key": "your-secure-api-key-here",
  "interval_minutes": 10
}
```
3. Run: Double-click `SystemMonitorAgent.exe`

### 3. Access Dashboard

Open your browser and navigate to:
```
http://localhost:8000
```

***

## 💻 How It Works

### Data Flow Process

1. **🔄 Data Collection**: The agent runs continuously, collecting system information every 10 minutes
2. **📡 Data Transmission**: Agent sends data to Django backend via REST API
3. **💾 Data Storage**: Backend stores system info and processes in database
4. **🖥️ Data Visualization**: Frontend fetches and displays data in user-friendly interface

### Using the Dashboard

#### **Computer Selection**
- View all monitored computers in the left sidebar
- Each computer shows basic info (OS, CPU cores, RAM, process count)
- Click on any computer name to view detailed information

#### **System Details Tab**
When you click on a computer, you'll see comprehensive system information:
- **Name**: Computer hostname
- **Operating System**: Platform and version
- **Processor**: CPU model and specifications  
- **CPU Cores & Threads**: Physical and logical processor count
- **RAM**: Total, used, and available memory in GB
- **Storage**: Total, used, and free disk space in GB

#### **Process Details Tab**
Switch to the "Process Details" tab to explore running processes:
- **Expandable Tree Structure**: See parent-child process relationships
- **Process Information**: PID, name, CPU usage, memory usage
- **Interactive Navigation**: Click ▶ to expand process children, ▼ to collapse
- **Search Functionality**: Filter processes by name or PID using the search box
- **Real-time Data**: Shows current process information from latest collection

#### **Historical Data**
Click the **📊 View History** button to see:
- **Timeline View**: Last 10 system snapshots with timestamps
- **Usage Trends**: CPU, memory, and disk usage over time  
- **Process Count History**: Track how process counts change
- **System Evolution**: Monitor system changes and performance patterns

***

## 🔧 Configuration

### Backend Configuration
Edit `process_monitor/settings.py`:
```python
# Change the API key for security
API_KEY = 'your-secure-api-key-change-this'
```

### Agent Configuration
**For Python Agent** - Edit `agent.py`:
```python
BACKEND_URL = "http://your-server:8000/api/system-data/"
API_KEY = "your-secure-api-key-here"  # Must match backend
INTERVAL_MINUTES = 10
```

**For EXE Agent** - Create `config.json`:
```json
{
  "backend_url": "http://your-server:8000/api/system-data/",
  "api_key": "your-secure-api-key-here",
  "interval_minutes": 10
}
```

***



## 🛠️ API Endpoints

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|---------------|
| `/api/system-data/` | POST | Agent submits system data | API Key Required |
| `/api/hosts/` | GET | List all monitored systems | Public |
| `/api/hosts/<hostname>/` | GET | Get system details | Public |
| `/api/hosts/<hostname>/history/` | GET | Get historical snapshots | Public |

***

## 🔍 Verification & Troubleshooting

### Check if everything is working:
1. **Backend**: Visit `http://localhost:8000/api/hosts/` - should return JSON
2. **Agent**: Check console for "✓ Successfully sent..." messages
3. **Dashboard**: See computer names in sidebar
4. **Data Flow**: Click on computer → view system details → see processes



## 📊 Features in Detail

- **🔄 Automated Monitoring**: Set-and-forget data collection
- **🖥️ Multi-System Dashboard**: Monitor entire network from one interface  
- **📈 Historical Tracking**: Performance trends over time
- **🔍 Process Analysis**: Detailed process tree with search
- **📱 Responsive Design**: Works on desktop, tablet, and mobile
- **⚡ Real-time Updates**: Fresh data every collection cycle
- **🛡️ Secure Communication**: API key authentication between agent and backend
- **💾 Automatic Cleanup**: Maintains optimal database size

***



