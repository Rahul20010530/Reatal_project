
#  Rewardz Book Rental System – Django Web Application (Detailed Documentation)

##  Project Overview
This Django project is a **complete student book rental system** built for the Rewardz technical exercise.  
It allows administrators to manage book rentals for students, automatically calculates fees, and integrates with the **OpenLibrary API** to fetch book metadata like page count and author.

---

#  Core Features

##  Student Rental Rules
- Students can rent any book **for the first 1 month free**.
- After the first month, rental fee =  
  **page_count / 100 per month**.

**Example:**
- 300-page book = `$3 per month`
- After 1 free month → billing starts from month 2.

---

## 🛠 Admin Features

### ✔ Start a new rental
- Admin enters **student name** + **book title**.
- The system fetches book info from OpenLibrary:
  - Title
  - Author
  - Page count
- Book automatically gets created in DB.
- Rental gets created with:
  - Start date = today
  - End date = +30 days
  - Fee = $0 (first month free)

### ✔ Extend a rental
- Admin selects how many months to extend.
- System recalculates fee:
  - First month free (if applicable)
  - Fee rules apply automatically

###  Add Book (Auto-Fetch)

**Admin → Books → Add Book**, a custom button:
```
Fetch from OpenLibrary
```
auto-fills:
- Author
- Page count

Based on the entered title.

###  Student Dashboard
Students can view their rentals at:
```
/students/me/
```
Shows:
- All rented books
- Status (Active/Returned)
- Total fee
- Rental dates

---

#  Project Structure

```
rewardz_rentals/
│
├── manage.py
│
├── rewardz_rentals/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── rentals/
    ├── admin.py
    ├── apps.py
    ├── forms.py
    ├── services.py
    ├── urls.py
    ├── views.py
    ├── models.py
    ├── templates/
    │   ├── base.html
    │   ├── rentals/student_dashboard.html
    │   └── admin/rentals/
    │       ├── start_rental.html
    │       ├── extend_rental.html
    │       └── book_form.html
    └── migrations/
```

---

# ⚙ Installation Guide

## 1. Create & activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate.bat  # Windows
source venv/bin/activate # Mac/Linux
```

## 2. Install required packages
```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install django requests
```

## 3. Apply migrations
```bash
python manage.py migrate
```

## 4. Create admin user
```bash
python manage.py createsuperuser
```

## 5. Start server
```bash
python manage.py runserver
```

Open:
```
http://127.0.0.1:8000/admin/
```

---

# URLs Guide

| Feature | URL |
|--------|------|
| Admin Panel | `/admin/` |
| Add Book | `/admin/rentals/book/add/` |
| Start Rental | `/admin/rentals/rental/start-rental/` |
| Extend Rental | `/admin/rentals/rental/<id>/extend/` |
| Student Dashboard | `/students/me/` |
| Student Dashboard (Admin) | `/students/<user_id>/` |

---

# OpenLibrary API Used

The system fetches book data using:

```
https://openlibrary.org/search.json?title=<BOOK_TITLE>
```

Fields extracted:
- `title`
- `author_name`
- `number_of_pages_median`

---

# Fee Calculation Logic

```
Total months = Ceil((new_end_date - start_date) / 30)
Billable months = total_months - 1    # first month free
Fee per month = page_count / 100
Total Fee = billable_months × fee_per_month
```