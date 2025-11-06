#!/usr/bin/env python3
"""
Network Monitor Dashboard
A real-time local network monitor that displays connected devices,
ping latency, and bandwidth usage through a web dashboard.
"""

import os
import time
import socket
import subprocess
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import psutil
from scapy.all import ARP, Ether, srp
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'network-monitor-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Global state
network_data = {
    'devices': [],
    'bandwidth': {'sent': 0, 'recv': 0, 'sent_rate': 0, 'recv_rate': 0},
    'last_update': None
}

monitoring_active = False


def get_local_ip():
    """Get the local IP address of this machine."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"


def get_network_range():
    """Get the network range for scanning (e.g., 192.168.1.0/24)."""
    local_ip = get_local_ip()
    # Assume /24 subnet
    parts = local_ip.split('.')
    network_range = f"{parts[0]}.{parts[1]}.{parts[2]}.0/24"
    return network_range


def scan_network():
    """Scan the local network for connected devices."""
    print("Scanning network for devices...")
    network_range = get_network_range()

    try:
        # Create ARP request
        arp = ARP(pdst=network_range)
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")
        packet = ether/arp

        # Send packet and get response
        result = srp(packet, timeout=3, verbose=0)[0]

        devices = []
        for sent, received in result:
            device = {
                'ip': received.psrc,
                'mac': received.hwsrc,
                'hostname': get_hostname(received.psrc),
                'latency': None,
                'status': 'online'
            }
            devices.append(device)

        return devices
    except Exception as e:
        print(f"Error scanning network: {e}")
        return []


def get_hostname(ip):
    """Get hostname for an IP address."""
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except:
        return "Unknown"


def ping_device(ip):
    """Ping a device and return latency in ms."""
    try:
        # Use ping command based on OS
        param = '-n' if os.name == 'nt' else '-c'
        command = ['ping', param, '1', '-W', '1', ip]

        output = subprocess.check_output(command, stderr=subprocess.STDOUT, universal_newlines=True)

        # Parse latency from output
        if os.name == 'nt':  # Windows
            if 'time=' in output or 'time<' in output:
                time_str = output.split('time')[-1].split('ms')[0]
                if '<' in time_str:
                    return 1  # Less than 1ms
                return float(time_str.replace('=', '').strip())
        else:  # Linux/Mac
            if 'time=' in output:
                time_str = output.split('time=')[1].split(' ')[0]
                return float(time_str)

        return None
    except subprocess.CalledProcessError:
        return None
    except Exception as e:
        print(f"Error pinging {ip}: {e}")
        return None


def monitor_bandwidth():
    """Monitor bandwidth usage."""
    global network_data

    net_io_start = psutil.net_io_counters()
    time.sleep(1)
    net_io_end = psutil.net_io_counters()

    # Calculate rates (bytes per second)
    sent_rate = net_io_end.bytes_sent - net_io_start.bytes_sent
    recv_rate = net_io_end.bytes_recv - net_io_start.bytes_recv

    network_data['bandwidth'] = {
        'sent': net_io_end.bytes_sent,
        'recv': net_io_end.bytes_recv,
        'sent_rate': sent_rate,
        'recv_rate': recv_rate
    }


def monitoring_loop():
    """Main monitoring loop that runs in background."""
    global network_data, monitoring_active

    scan_counter = 0

    while monitoring_active:
        try:
            # Scan for devices every 30 seconds
            if scan_counter % 30 == 0:
                devices = scan_network()
                network_data['devices'] = devices
                scan_counter = 0

            # Update ping for all known devices
            for device in network_data['devices']:
                latency = ping_device(device['ip'])
                device['latency'] = latency
                device['status'] = 'online' if latency is not None else 'offline'

            # Update bandwidth
            monitor_bandwidth()

            # Update timestamp
            network_data['last_update'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Emit update to all connected clients
            socketio.emit('network_update', network_data)

            scan_counter += 1
            time.sleep(1)  # Update every second

        except Exception as e:
            print(f"Error in monitoring loop: {e}")
            time.sleep(1)


@app.route('/')
def index():
    """Render the main dashboard page."""
    return render_template('index.html')


@app.route('/api/data')
def get_data():
    """API endpoint to get current network data."""
    return jsonify(network_data)


@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    print('Client connected')
    emit('network_update', network_data)


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    print('Client disconnected')


@socketio.on('start_monitoring')
def handle_start_monitoring():
    """Start the monitoring process."""
    global monitoring_active

    if not monitoring_active:
        monitoring_active = True
        thread = threading.Thread(target=monitoring_loop)
        thread.daemon = True
        thread.start()
        print('Monitoring started')


if __name__ == '__main__':
    # Start monitoring automatically
    monitoring_active = True
    monitor_thread = threading.Thread(target=monitoring_loop)
    monitor_thread.daemon = True
    monitor_thread.start()

    # Run the Flask app
    local_ip = get_local_ip()
    print(f"\n{'='*60}")
    print(f"Network Monitor Dashboard Starting...")
    print(f"Access the dashboard at: http://{local_ip}:5000")
    print(f"{'='*60}\n")

    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
