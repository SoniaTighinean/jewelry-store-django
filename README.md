# Jewelry Store

Online jewelry store built with Django and PostgreSQL. The user interface is in Romanian.

## Features
- Product catalog with product detail pages
- User registration with email confirmation
- Login, profile and password change
- Promotional emails
- Contact form

## Run locally
1. Create a PostgreSQL database and user matching `proiect/settings.py`, with a schema named `django`.
2. Create a `.env` file with `SECRET_KEY`, `DB_PASSWORD` and `EMAIL_HOST_PASSWORD`.
3. Run:

```
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```