# Placement Portal System

## Overview

This is a web-based placement management system built using Flask. It supports three roles:

* Admin
* Company
* Student

The system allows companies to post job drives, students to apply, and admin to manage the entire process.

---

## Features

* User registration and login
* Role-based dashboards (Admin, Company, Student)
* Drive creation and approval system
* Student application system
* Shortlist / Reject candidates
* Resume upload functionality
* Search functionality in admin dashboard

---

## Technologies Used

* Flask (Backend)
* SQLAlchemy (ORM)
* Jinja2 (Templates)
* Bootstrap (Frontend)
* SQLite (Database)

---

## How to Run the Project

### step 1: Setup Virtual Environment (Recommended)

python -m venv venv
source venv/bin/activate   (Mac/Linux)
venv\Scripts\activate      (Windows)

### step 2: Install Dependencies

pip install -r requirements.txt

### Step 3: Run the application

python app.py

### Step 4: Open browser

Go to: http://127.0.0.1:5000/

---

## Default Admin Credentials

Username: admin
Password: admin123

---

## Notes

* Resume upload is stored in static/resumes/
* Only approved companies can create drives
* Students can apply only once per drive

---

## Author

Samyuktha Pasumarthi

