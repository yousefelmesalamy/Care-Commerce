# MEDUSA STORE

A modern e-commerce platform built with Django.

## Features

- Product catalog with categories and brands
- Shopping cart functionality
- Pre-order system for out-of-stock items
- Promo code support
- Order management
- Responsive design

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/medusa-store.git
cd medusa-store
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

7. Access the site at `http://127.0.0.1:8000/`

## Project Structure
```
medusa-store/
├── shop/                   # Main app
│   ├── models.py          # Database models
│   ├── views.py           # View functions
│   ├── urls.py            # URL routing
│   ├── forms.py           # Django forms
│   └── templates/         # HTML templates
├── media/                 # User-uploaded files
├── static/                # Static files (CSS, JS, images)
├── manage.py
└── requirements.txt
```

## Technologies Used

- Django 4.2
- Python 3.x
- SQLite (development)
- HTML/CSS/JavaScript

## License

This project is licensed under the MIT License.