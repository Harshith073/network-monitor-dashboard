# Network Monitor Dashboard

A real-time local network monitor built in Python that displays connected devices, ping latency, and bandwidth usage through a clean web dashboard.

## Features

- **Real-time Network Scanning**: Automatically discovers all devices connected to your local network
- **Ping Latency Monitoring**: Continuously monitors the response time of each device
- **Bandwidth Usage Tracking**: Displays real-time upload and download speeds with interactive charts
- **Clean Web Interface**: Modern, responsive dashboard accessible from any browser
- **Live Updates**: Uses WebSocket (Socket.IO) for real-time data updates
- **Device Information**: Shows IP address, MAC address, hostname, and online/offline status

## Screenshots

The dashboard displays:
- Connected device count
- Real-time bandwidth usage (upload/download speeds)
- Interactive bandwidth chart
- List of all network devices with latency information
- Color-coded status indicators (green for good latency, yellow for medium, red for poor)

## Requirements

- Python 3.7 or higher
- Root/Administrator privileges (required for network scanning)
- Local network access

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd network-monitor-dashboard
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install system dependencies

**On Linux (Debian/Ubuntu):**
```bash
sudo apt-get update
sudo apt-get install nmap
```

**On macOS:**
```bash
brew install nmap
```

**On Windows:**
- Download and install Nmap from https://nmap.org/download.html
- Ensure it's added to your PATH

## Usage

### Running the application

The application requires root/administrator privileges to perform network scanning:

**On Linux/Mac:**
```bash
sudo python3 app.py
```

**On Windows (run as Administrator):**
```bash
python app.py
```

### Accessing the dashboard

Once the application starts, you'll see output like:

```
============================================================
Network Monitor Dashboard Starting...
Access the dashboard at: http://192.168.1.100:5000
============================================================
```

Open your web browser and navigate to the displayed URL. The dashboard will automatically:
1. Scan your local network for devices
2. Monitor ping latency for each device
3. Track bandwidth usage in real-time
4. Update the display every second

### Accessing from other devices

The dashboard is accessible from any device on your local network. Simply navigate to `http://<server-ip>:5000` where `<server-ip>` is the IP address of the machine running the application.

## How It Works

### Backend (Python)

- **Flask**: Web framework serving the dashboard
- **Flask-SocketIO**: Provides real-time bidirectional communication
- **Scapy**: Performs ARP scanning to discover network devices
- **psutil**: Monitors system network statistics for bandwidth tracking
- **subprocess**: Executes ping commands to measure latency

### Frontend

- **HTML/CSS/JavaScript**: Clean, responsive user interface
- **Socket.IO Client**: Receives real-time updates from the server
- **Chart.js**: Renders interactive bandwidth usage charts

### Monitoring Process

1. **Network Scanning** (every 30 seconds):
   - Sends ARP requests to all IPs in the local subnet
   - Discovers active devices and their MAC addresses
   - Resolves hostnames where possible

2. **Latency Monitoring** (every second):
   - Pings each discovered device
   - Measures round-trip time
   - Updates device status (online/offline)

3. **Bandwidth Tracking** (every second):
   - Reads system network I/O counters
   - Calculates upload/download rates
   - Sends data to connected clients

## Configuration

### Changing the port

Edit `app.py` and modify the port in the last line:

```python
socketio.run(app, host='0.0.0.0', port=5000, debug=False)
```

### Adjusting scan intervals

In `app.py`, modify the `monitoring_loop()` function:

```python
# Scan for devices every 30 seconds
if scan_counter % 30 == 0:  # Change 30 to your desired interval
```

## Troubleshooting

### Permission Issues

If you get permission errors:
- **Linux/Mac**: Make sure to run with `sudo`
- **Windows**: Run the command prompt as Administrator

### No devices showing up

- Ensure you're on the same network as the devices you want to monitor
- Check that your firewall isn't blocking ARP requests
- Verify that the network range is correct (defaults to /24 subnet)

### Port already in use

If port 5000 is already in use, change the port number in `app.py` (see Configuration section)

### Dependencies installation fails

If Scapy installation fails:
- **Linux**: `sudo apt-get install python3-dev libpcap-dev`
- **Mac**: `brew install libpcap`
- **Windows**: Install Npcap from https://npcap.com/

## Security Considerations

- This tool requires root/administrator privileges and performs network scanning
- Use only on networks you own or have permission to monitor
- The web interface has no authentication - ensure it's only accessible on trusted networks
- Consider adding authentication if exposing to untrusted networks

## License

MIT License - Feel free to use and modify as needed

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Future Enhancements

Potential features for future versions:
- Device name customization
- Historical data storage and charts
- Email/notification alerts for device status changes
- Support for multiple subnets
- Authentication and user management
- Export data to CSV/JSON
- Port scanning and service detection
- Network traffic analysis

## Credits

Built with:
- [Flask](https://flask.palletsprojects.com/)
- [Flask-SocketIO](https://flask-socketio.readthedocs.io/)
- [Scapy](https://scapy.net/)
- [psutil](https://github.com/giampaolo/psutil)
- [Chart.js](https://www.chartjs.org/)
