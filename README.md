📊 System Monitoring Dashboard on RHEL 9.6 using Podman + msmtp alerts

A production-style system monitoring dashboard built with Python (Flask), PostgreSQL, and Nginx, fully containerized using Podman Compose on Red Hat Enterprise Linux 9.6.

The application monitors system resources, stores historical metrics in a PostgreSQL database, and automatically sends email notifications when resource usage reaches critical thresholds.


📷 Dashboard Preview

“Dashboard Screenshot” (screenshots/'Screenshot from 2026-06-29 15-37-57.png')


🚀 Features

- 📈 Monitor CPU, RAM, and Disk usage in real time.
- 🗄️ Store system metrics in a PostgreSQL database.
- 🌐 Serve the application through an Nginx Reverse Proxy.
- 📧 Automatically send email alerts using msmtp whenever system resources exceed predefined thresholds.
- 🔐 Secure sensitive configuration using environment variables stored in the “.env” file.
- 📜 Display recent system metrics through a clean and responsive web interface.


🏗️ Architecture

                Browser
                   │
                   ▼
            Nginx Reverse Proxy
                   │
                   ▼
            Flask Application
                   │
                   ▼
          PostgreSQL Database

All containers communicate through an isolated Podman network.


🛠️ Tech Stack

- Red Hat Enterprise Linux 9.6
- Podman
- Podman Compose
- Python 3
- Flask
- PostgreSQL 15
- Nginx
- msmtp
- HTML
- CSS


💡 Skills Demonstrated

- Rootless container deployment
- Multi-container application architecture
- Container networking
- Reverse proxy configuration
- PostgreSQL integration
- Persistent storage
- Environment variable management
- SMTP email notifications using msmtp
- Linux system resource monitoring
- Infrastructure deployment using Podman Compose


📂 Project Structure

.
├── app/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── nginx/
│   ├── Dockerfile
│   └── default.conf
│
├── screenshots/
│   └──Screenshot .png
│
├── docker-compose.yml
├── .env
├── .gitignore
└── README.md


⚙️ Environment Variables

Create a “.env” file in the project root.

DB_USER= your_database_user
DB_PASSWORD= your_database_password
DB_NAME= your_database_name
DB_HOST= postgres-db

ALERT_EMAIL_SENDER= your_email@gmail.com
ALERT_EMAIL_PASSWORD= your_app_password
ALERT_EMAIL_RECEIVER= receiver@gmail.com


🚀 Deployment

Build and start the containers.

Podman-compose up -d --build

Verify that the containers are running.

Podman ps


🌍 Access the Application

Open your browser and visit:

http://localhost:8090


📧 Email Alerting

The application continuously monitors CPU, RAM, and Disk utilization.

Whenever a predefined threshold is exceeded, an automated email notification is sent using msmtp running inside the application container.

SMTP credentials are securely provided through environment variables defined in the “.env” file.


📊 Database

System metrics are stored in a PostgreSQL database, allowing the dashboard to display recent historical resource usage after each scan.


🔮 Future Improvements

- User authentication
- Interactive charts
- REST API
- Prometheus integration
- Grafana dashboards
- HTTPS support
- Kubernetes deployment


📄 License

This project is licensed under the MIT License.

