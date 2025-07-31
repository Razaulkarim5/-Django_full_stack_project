
# 📈 Strategy Performance Web App (Django + PostgreSQL)

A web application built using Django to analyze and display trading strategy performance, signal accuracy, and slippage metrics. Designed for cryptocurrency strategy evaluation with support for PostgreSQL as the backend database.

---

## 🗂 Project Structure Overview

```
strategy_performance/
├── manage.py
├── requirements.txt
├── strategy_performance/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── performance_app/                   # Main Django app
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── views.py
│   ├── urls.py
│   ├── templatetags/
│   │   └── dict_access.py             # Custom template tag
│   ├── templates/performapp/          # HTML Templates
│   │   ├── auth.html, base.html, home.html, etc.
│   ├── management/commands/           # Custom Django admin commands
│   │   ├── calculate_monthly_performance.py
│   │   ├── fetch_data_from_server.py
│   │   ├── load+calculate_slippage.py
│   │   └── etc.
```

---

## ⚙️ Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/RS-web-application.git
cd RS-web-application/strategy_performance
```

### 2. Setup Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# OR
source venv/bin/activate  # Linux/Mac
```

### 3. Install Required Packages
```bash
pip install -r requirements.txt
```

### 4. Setup PostgreSQL Connection
Edit `strategy_performance/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 5. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Admin Panel)
```bash
python manage.py createsuperuser
```

### 7. Start Server
```bash
python manage.py runserver
```

---

## 💻 Pages Overview

| URL                     | Description                        |
|-------------------------|------------------------------------|
| `/`                     | Home Dashboard                     |
| `/strategy/`            | Strategy Overview                  |
| `/signal/`              | Signal Accuracy                    |
| `/slippage/`            | Slippage Report                    |
| `/account/`             | Manage User Account                |

---

## 🔁 Custom Management Commands

Run scripts like:
```bash
python manage.py calculate_monthly_performance
python manage.py fetch_coinbase_hourly_data_benchmark
```

---

## 🧩 Contributions

Developers can:
- Extend new views and templates in `views.py` and `templates/`
- Add strategy logic in `management/commands/`
- Modify slippage or benchmark logic in modular scripts

---

## 📝 License

MIT License (or your choice)
