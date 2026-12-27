# SoniGems: Jewelry Store

A web application for an online jewelry shop, built with Django and PostgreSQL. The user interface is in Romanian.

## Features

**Catalog**
- Product listing by category, with filtering (name, price range, date added), price sorting and pagination
- Product detail pages
- Product creation for users with the right permission, with the sale price computed from purchase price and markup

**Accounts**
- Custom user model with extra profile fields
- Registration with email confirmation
- Login with "remember me", profile page and password change
- Email alerts to admins after repeated failed logins

**Marketing and administration**
- Promotional emails targeted by each user's product viewing history
- Contact form with custom server-side validation
- Customized Django admin panel
- Restricted log pages and a custom 403 page

The shopping cart is not implemented yet.

## Tech stack

Python, Django 5.2, PostgreSQL, HTML, CSS

## Run locally

1. Clone the repository and install the dependencies:

```bash
git clone https://github.com/SoniaTighinean/jewelry-store-django.git
cd jewelry-store-django
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

2. Create the database in `psql`:

```sql
CREATE USER sonia WITH PASSWORD 'your_password';
CREATE DATABASE magazinbijuterii OWNER sonia;
\c magazinbijuterii
CREATE SCHEMA django AUTHORIZATION sonia;
```

3. Create a `.env` file next to `manage.py`:

```
SECRET_KEY='a-long-random-string'
DB_PASSWORD='your_password'
EMAIL_HOST_PASSWORD='your_gmail_app_password'
```

Sending email also requires your own address in `EMAIL_HOST_USER` (`proiect/settings.py`).

4. Start the application:

```bash
python manage.py migrate
python manage.py loaddata demo
python manage.py createsuperuser
python manage.py runserver
```

To run the test suite:

```bash
python manage.py test --settings=proiect.settings_test
```

Open http://127.0.0.1:8000/. The `loaddata demo` command populates sample categories, brands, materials, suppliers, offers and products; you can also manage them from http://127.0.0.1:8000/admin/.