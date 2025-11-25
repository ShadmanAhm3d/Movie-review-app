
---

# **README.md**

```markdown
# 🎬 Movie Review App

A simple full-stack Movie Review application consisting of:

- **Frontend:** Static HTML (`frontend/index.html`)
- **Backend:** Flask API (`backend/app.py`)
- **Database:** PostgreSQL
- **Deployment Target:** Ubuntu EC2 Instance

This guide walks you through **cloning the project**, **configuring PostgreSQL**, and **running both frontend & backend** on an EC2 Ubuntu server.

---

# 📁 Project Structure

```

movie_review_app/
│
├── backend/
│   ├── app.py
│   └── requirements.txt   # optional (you can generate it)
│
└── frontend/
└── index.html

````

---

# 🚀 Deployment Guide (EC2 Ubuntu)

Follow the steps below on your **Ubuntu EC2 instance**.

---

# 1️⃣ Update System & Install Required Packages

```bash
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install -y python3 python3-pip python3-venv

# Install PostgreSQL
sudo apt install -y postgresql postgresql-contrib
````

---

# 2️⃣ PostgreSQL Setup

### Switch to postgres user:

```bash
sudo -i -u postgres
```

### Enter PostgreSQL shell:

```bash
psql
```

### Run the following SQL commands:

```sql
-- Set password for postgres user
ALTER USER postgres PASSWORD 'sa';

-- Create database
CREATE DATABASE movie_review_db;

-- Verify
\l

-- Exit PostgreSQL
\q
```

Exit postgres user:

```bash
exit
```

---

# 3️⃣ Clone the Repository

```bash
cd ~
git clone <your_repo_url> movie_review_app
cd movie_review_app
```

---

# 4️⃣ Backend Setup (Flask API)

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate

# Install backend dependencies
pip install flask flask-cors psycopg2-binary werkzeug
```

> Optional: Generate `requirements.txt`
> `pip freeze > requirements.txt`

---

# 5️⃣ Run Backend Server

The backend automatically initializes database tables via `init_db()`.

Run:

```bash
cd ~/movie_review_app/backend
source venv/bin/activate
python3 app.py
```

Backend runs on:

```
http://0.0.0.0:5000
```

---

# 6️⃣ Run Frontend

The frontend is a static file. Serve it using Python:

```bash
cd ~/movie_review_app/frontend
python3 -m http.server 8000
```

Frontend runs on:
###DONT FORGET TO CHANGE API_URL in index.html to your ec2 IP

```
http://<EC2_PUBLIC_IP>:8000
```

---

# 7️⃣ AWS EC2 Security Group Rules

Open these inbound ports in the AWS console:

| Port | Description            |
| ---- | ---------------------- |
| 22   | SSH                    |
| 5000 | Flask Backend          |
| 8000 | Frontend Static Server |

---

# 8️⃣ API Endpoints Overview

| Method | Endpoint            | Description        |
| ------ | ------------------- | ------------------ |
| POST   | `/api/register`     | Register a user    |
| POST   | `/api/login`        | Login              |
| POST   | `/api/logout`       | Logout             |
| GET    | `/api/reviews`      | List user reviews  |
| POST   | `/api/reviews`      | Create review      |
| DELETE | `/api/reviews/<id>` | Delete review      |
| GET    | `/api/user`         | Get logged-in user |

---

# 🗄 Database Configuration

The backend uses the following settings:

```python
DB_CONFIG = {
    'dbname': 'movie_review_db',
    'user': 'postgres',
    'password': 'sa',
    'host': 'localhost',
    'port': '5432'
}
```

Tables are automatically created:

* `users`
* `reviews`

---

# 🐞 Troubleshooting

### PostgreSQL password not accepted?

```bash
sudo -i -u postgres psql -c "ALTER USER postgres PASSWORD 'sa';"
```

### PostgreSQL not running?

```bash
sudo systemctl status postgresql
sudo systemctl restart postgresql
```

### Backend cannot connect to DB?

Check if DB is listening on port 5432:

```bash
ss -lnpt | grep 5432
```

---

# 🎉 All Set!

Your app now runs at:

* **Frontend:** `http://<EC2_PUBLIC_IP>:8000`
* **Backend:** `http://<EC2_PUBLIC_IP>:5000`

---

If you want, I can also create:

* `requirements.txt`
* `systemd` service so Flask runs in background
* NGINX reverse-proxy config
* Dockerfile + docker-compose setup

Just ask! 😄

```

---

If you want this as an actual file download, I can generate it as well.
```

