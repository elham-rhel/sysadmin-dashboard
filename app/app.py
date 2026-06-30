import os
import psutil
import smtplib
import psycopg2
from psycopg2.extras import RealDictCursor
from email.mime.text import MIMEText
from datetime import datetime
from flask import Flask, render_template_string, redirect, url_for

app = Flask(__name__)

# Professional System Monitoring Dashboard UI (Fully English & Responsive)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
    <meta charset="UTF-8">
    <title>SysAdmin Dashboard - pro_dashboard</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f6f9; margin: 0; padding: 20px; color: #333; }
        .container { max-width: 900px; margin: auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
        h1 { color: #2c3e50; text-align: center; margin-bottom: 30px; border-bottom: 2px solid #ecf0f1; padding-bottom: 15px; }
        .metrics-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px; }
        .card { background: #f8f9fa; padding: 20px; border-radius: 8px; text-align: center; border-left: 5px solid #3498db; }
        .card.ram { border-left-color: #9b59b6; }
        .card.disk { border-left-color: #2ecc71; }
        .card h3 { margin: 0 0 10px 0; color: #7f8c8d; }
        .card p { font-size: 24px; font-weight: bold; margin: 0; color: #2c3e50; }
        .btn { display: inline-block; background-color: #34495e; color: white; padding: 12px 20px; border: none; border-radius: 6px; cursor: pointer; text-decoration: none; font-size: 14px; margin-right: 10px; font-weight: bold; }
        .btn:hover { background-color: #2c3e50; }
        .btn-refresh { background-color: #27ae60; }
        .btn-refresh:hover { background-color: #219653; }
        .alert-box { background-color: #fcedea; border: 1px solid #f5c2c2; color: #c0392b; padding: 15px; border-radius: 8px; margin-top: 25px; border-left: 5px solid #e74c3c; }
        .alert-box h4 { margin: 0 0 5px 0; font-size: 16px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #ecf0f1; color: #2c3e50; }
        tr:hover { background-color: #fdfdfd; }
        .actions { text-align: center; margin-bottom: 30px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Welcome to the System Dashboard</h1>
        
        <div class="metrics-grid">
            <div class="card">
                <h3>CPU Usage</h3>
                <p>{{ current_metrics.cpu }}%</p>
            </div>
            <div class="card ram">
                <h3>RAM Usage</h3>
                <p>{{ current_metrics.ram }}%</p>
            </div>
            <div class="card disk">
                <h3>Disk Usage</h3>
                <p>{{ current_metrics.disk }}%</p>
            </div>
        </div>

        <div class="actions">
            <a href="{{ url_for('refresh_metrics') }}" class="btn btn-refresh">🔄 Refresh and Scan System Now</a>
        </div>

        <div class="alert-box">
            <h4>🚨 Critical Alert Log (Last Emergency Detected):</h4>
            {% if last_critical %}
                <p>High consumption detected for <strong>{{ last_critical.metric_name }}</strong> reaching <strong>{{ last_critical.value }}%</strong> at: <code>{{ last_critical.timestamp }}</code></p>
            {% else %}
                <p style="color: #27ae60; margin: 0;">✅ System is completely stable. No critical incidents recorded yet.</p>
            {% endif %}
        </div>

        <h3>📊 Last 5 System Metric Logs:</h3>
        <table>
            <thead>
                <tr>
                    <th>Timestamp</th>
                    <th>CPU %</th>
                    <th>RAM %</th>
                    <th>Disk %</th>
                </tr>
            </thead>
            <tbody>
                {% for log in history %}
                <tr>
                    <td><code>{{ log.timestamp }}</code></td>
                    <td>{{ log.cpu_usage }}%</td>
                    <td>{{ log.ram_usage }}%</td>
                    <td>{{ log.disk_usage }}%</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="4" style="text-align: center; color: #95a5a6;">No records found. Please click the refresh button to scan.</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</body>
</html>
"""

# Secure Database Connection reading from environment variables (.env via compose)
def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'postgres-db'),
        database=os.environ.get('DB_NAME', 'mydb'),
        user=os.environ.get('DB_USER', 'myuser'),
        password=os.environ.get('DB_PASSWORD')
    )

def create_tables():
    conn = get_db_connection()
    cur = conn.cursor()
    # Table for historical routine metric records
    cur.execute('''
        CREATE TABLE IF NOT EXISTS system_logs (
            id SERIAL PRIMARY KEY,
            cpu_usage REAL NOT NULL,
            ram_usage REAL NOT NULL,
            disk_usage REAL NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    # Table for tracking critical thresholds exceeded
    cur.execute('''
        CREATE TABLE IF NOT EXISTS critical_alerts (
            id SERIAL PRIMARY KEY,
            metric_name VARCHAR(50) NOT NULL,
            value REAL NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()
    cur.close()
    conn.close()

# Secure and Automated Email Alert System
def send_emergency_alert(metric_name, value):
    SENDER_EMAIL = os.environ.get('ALERT_EMAIL_SENDER')
    APP_PASSWORD = os.environ.get('ALERT_EMAIL_PASSWORD')
    RECEIVER_EMAIL = os.environ.get('ALERT_EMAIL_RECEIVER')

    if not all([SENDER_EMAIL, APP_PASSWORD, RECEIVER_EMAIL]):
        print("🔴 Error: Email alert configurations are missing in .env file")
        return False

    subject = f"🚨 EMERGENCY: High {metric_name} Detected!"
    body = f"Alert triggered at {datetime.now()}\n\nWarning: {metric_name} usage has reached {value}%!"
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, [RECEIVER_EMAIL], msg.as_string())
        print(f"🔹 Emergency Email Sent Successfully for {metric_name}!")
        return True
    except Exception as e:
        print(f"🔴 Email Alert Failed to Send: {e}")
        return False

@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # 1. Fetch last 5 metrics for history table
    cur.execute('SELECT cpu_usage, ram_usage, disk_usage, timestamp FROM system_logs ORDER BY id DESC LIMIT 5;')
    history = cur.fetchall()
    
    # 2. Fetch the latest critical alert recorded
    cur.execute('SELECT metric_name, value, timestamp FROM critical_alerts ORDER BY id DESC LIMIT 1;')
    last_critical = cur.fetchone()
    
    cur.close()
    conn.close()
    
    # Define top default values if history is empty
    current_metrics = {
        "cpu": history[0]['cpu_usage'] if history else 0,
        "ram": history[0]['ram_usage'] if history else 0,
        "disk": history[0]['disk_usage'] if history else 0
    }
    
    return render_template_string(HTML_TEMPLATE, history=history, last_critical=last_critical, current_metrics=current_metrics)

@app.route('/refresh')
def refresh_metrics():
    # Read raw system data directly from container environment
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Save the current loop reading to system logs
    cur.execute('INSERT INTO system_logs (cpu_usage, ram_usage, disk_usage) VALUES (%s, %s, %s);', (cpu, ram, disk))
    
    # Scan for emergency state (Threshold 85%) and trigger alerting pipeline
    THRESHOLD = 85.0
    if cpu > THRESHOLD:
        cur.execute('INSERT INTO critical_alerts (metric_name, value) VALUES (%s, %s);', ('CPU', cpu))
        send_emergency_alert("CPU", cpu)
    if ram > THRESHOLD:
        cur.execute('INSERT INTO critical_alerts (metric_name, value) VALUES (%s, %s);', ('RAM', ram))
        send_emergency_alert("RAM", ram)
    if disk > THRESHOLD:
        cur.execute('INSERT INTO critical_alerts (metric_name, value) VALUES (%s, %s);', ('DISK', disk))
        send_emergency_alert("DISK", disk)
        
    conn.commit()
    cur.close()
    conn.close()
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    create_tables()
    app.run(host='0.0.0.0', port=5000)
