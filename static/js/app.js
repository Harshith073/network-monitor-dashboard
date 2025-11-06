// Initialize Socket.IO connection
const socket = io();

// Chart configuration
let bandwidthChart;
const maxDataPoints = 30;
const chartData = {
    labels: [],
    datasets: [
        {
            label: 'Download (KB/s)',
            data: [],
            borderColor: 'rgb(99, 102, 234)',
            backgroundColor: 'rgba(99, 102, 234, 0.1)',
            tension: 0.4,
            fill: true
        },
        {
            label: 'Upload (KB/s)',
            data: [],
            borderColor: 'rgb(118, 75, 162)',
            backgroundColor: 'rgba(118, 75, 162, 0.1)',
            tension: 0.4,
            fill: true
        }
    ]
};

// Initialize the chart
function initChart() {
    const ctx = document.getElementById('bandwidthChart').getContext('2d');
    bandwidthChart = new Chart(ctx, {
        type: 'line',
        data: chartData,
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Time'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Speed (KB/s)'
                    },
                    beginAtZero: true
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

// Update the bandwidth chart with new data
function updateChart(bandwidth) {
    const now = new Date();
    const timeLabel = now.toLocaleTimeString();

    const downloadKB = (bandwidth.recv_rate / 1024).toFixed(2);
    const uploadKB = (bandwidth.sent_rate / 1024).toFixed(2);

    chartData.labels.push(timeLabel);
    chartData.datasets[0].data.push(downloadKB);
    chartData.datasets[1].data.push(uploadKB);

    // Keep only the last maxDataPoints
    if (chartData.labels.length > maxDataPoints) {
        chartData.labels.shift();
        chartData.datasets[0].data.shift();
        chartData.datasets[1].data.shift();
    }

    bandwidthChart.update('none'); // Update without animation for smoothness
}

// Format bytes to human-readable format
function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Update the stats display
function updateStats(data) {
    // Update device count
    document.getElementById('deviceCount').textContent = data.devices.length;

    // Update bandwidth speeds
    const downloadSpeed = formatBytes(data.bandwidth.recv_rate) + '/s';
    const uploadSpeed = formatBytes(data.bandwidth.sent_rate) + '/s';
    document.getElementById('downloadSpeed').textContent = downloadSpeed;
    document.getElementById('uploadSpeed').textContent = uploadSpeed;

    // Update last update time
    document.getElementById('lastUpdate').textContent = data.last_update || 'Never';
}

// Get latency class for color coding
function getLatencyClass(latency) {
    if (latency === null) return '';
    if (latency < 50) return 'good';
    if (latency < 100) return 'medium';
    return 'bad';
}

// Update the devices list
function updateDevicesList(devices) {
    const devicesList = document.getElementById('devicesList');

    if (devices.length === 0) {
        devicesList.innerHTML = '<div class="loading">No devices found. Scanning...</div>';
        return;
    }

    // Sort devices by IP address
    devices.sort((a, b) => {
        const aNum = a.ip.split('.').map(num => parseInt(num));
        const bNum = b.ip.split('.').map(num => parseInt(num));
        for (let i = 0; i < 4; i++) {
            if (aNum[i] !== bNum[i]) return aNum[i] - bNum[i];
        }
        return 0;
    });

    devicesList.innerHTML = devices.map(device => {
        const latencyClass = getLatencyClass(device.latency);
        const statusClass = device.status === 'online' ? '' : 'offline';
        const latencyDisplay = device.latency !== null
            ? `${device.latency.toFixed(1)} ms`
            : 'N/A';

        return `
            <div class="device-card ${statusClass}">
                <div class="device-status ${statusClass}"></div>
                <div class="device-info">
                    <div class="device-ip">${device.ip}</div>
                    <div class="device-details">
                        <div><strong>Hostname:</strong> ${device.hostname}</div>
                        <div class="device-mac"><strong>MAC:</strong> ${device.mac}</div>
                    </div>
                </div>
                <div class="device-latency">
                    <div class="latency-value ${latencyClass}">${latencyDisplay}</div>
                    <div class="latency-label">Latency</div>
                </div>
            </div>
        `;
    }).join('');
}

// Update connection status indicator
function updateConnectionStatus(connected) {
    const statusDot = document.getElementById('connectionStatus');
    const statusText = document.getElementById('statusText');

    if (connected) {
        statusDot.className = 'status-dot connected';
        statusText.textContent = 'Connected';
    } else {
        statusDot.className = 'status-dot disconnected';
        statusText.textContent = 'Disconnected';
    }
}

// Socket.IO event handlers
socket.on('connect', () => {
    console.log('Connected to server');
    updateConnectionStatus(true);
    socket.emit('start_monitoring');
});

socket.on('disconnect', () => {
    console.log('Disconnected from server');
    updateConnectionStatus(false);
});

socket.on('network_update', (data) => {
    console.log('Received network update:', data);

    // Update all dashboard components
    updateStats(data);
    updateDevicesList(data.devices);
    updateChart(data.bandwidth);
});

// Initialize chart on page load
window.addEventListener('load', () => {
    initChart();
    console.log('Dashboard initialized');
});
