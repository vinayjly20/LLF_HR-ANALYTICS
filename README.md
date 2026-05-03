# LLF HR Analytics Dashboard

## PowerShell Setup Commands

Open PowerShell inside your project folder:
  C:\Users\Vinay Kumar S M\PycharmProjects\LLF_HR Analytics

### Step 1 — Install dependencies
```
pip install -r requirements.txt
```

### Step 2 — Run the server
```
python manage.py runserver
```

### Step 3 — Open in browser
```
http://127.0.0.1:8000/
```

---

## Project Structure

```
LLF_HR Analytics/
├── manage.py
├── requirements.txt
│
├── config/                 ← Django config package
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── analytics/              ← Main app
│   ├── __init__.py
│   ├── apps.py
│   ├── urls.py
│   ├── views.py
│   ├── data_service.py
│   ├── data.xlsx           ← Employee data file
│   └── migrations/
│       └── __init__.py
│
├── templates/
│   └── analytics/
│       └── dashboard.html
│
└── static/
    └── css/
        └── dashboard.css
```

---

## To update data
Replace analytics/data.xlsx with a new file and restart the server.

## JSON API
http://127.0.0.1:8000/api/data/
