# 🏥 Patient Records Management Web App

A simple Django-based web application that allows users to upload and view patient records from CSV files. Built using Python 3.10, Django 5, and SQLite, with a clean user interface powered by Django templates.

### ✅ Features

* 📋 Upload one or more CSV files to import patient and visit records

* 🧾 View all patients and their visits in a sortable table (sorted by visit date ascending)

* ⚠️ Skip duplicate records and empty rows during import

* 💬 Friendly UI messages for successful uploads and duplicate rows

* 🎨 Responsive and neat frontend layout using built-in Django templating

### 🗂 Models

Patient
* mr_number: Integer (Medical Record Number - Primary Identifier)

* first_name: CharField

* last_name: CharField

* date_of_birth: DateField (optional)

Visit
* patient: ForeignKey to Patient

* date: Date of visit (DateTimeField)

* reason: Text reason for the visit

## 🛠 Setup Instructions

1. Unzip the folder

```bash 
cd patient_management
```

2. Install Dependencies

```bash 
pip install -r requirements.txt
```

3. Run Migrations

```bash
python manage.py migrate
```

4. Start the Server

```bash
python manage.py runserver
```

Once the server is running, open your browser and navigate to:

http://127.0.0.1:8000

## 📄 CSV Upload Format

The upload accepts CSV files with the following headers:

```bash
mr_number,first_name,last_name,dob,date,reason

1001,John,Doe,1985-05-20,2023-01-01 10:00:00,Fever
```

* Multiple files can be selected.
* Records are skipped if:

    * Any field is empty

    * The record is a duplicate (mr_number + date + reason already exists)

## 📋 How It Works

* Upload View

    * Accepts one or more CSV files.

    * Skips empty or malformed rows.

    * Detects duplicates and reports them.

    * Adds non-duplicate records to the database.

* Patient List View

    * Shows a list of all patients with their visit history.

    * Sorted by visit date in ascending order.

    * Displays UI messages for uploads and empty states.

## 💡 Developer Notes
* Built using Django templates (no frontend frameworks).

* Uses messages framework for user notifications.

* Styling is simple and clean using CSS in the template.

* SQLite used for simplicity and portability.

## 📦 requirements.txt

```bash
Django>=5.0,<6.0
```
*(Only Django is used explicitly. pytz, sqlparse, and asgiref are indirect dependencies of Django and managed automatically.)*

## 🧪 Running Tests

This project includes test cases to ensure correct file uploads, duplicate detection, and data integrity.

To run the test suite, use the following command:

```bash
python manage.py test
```

This will:

* Run all unit tests in the records app.

* Check for proper CSV import.

* Confirm duplicate records are skipped.

* Ensure patients and visits are stored correctly.

## 🧹 Resetting the Database (Optional)
If you want to clear all existing data:
```bash
python manage.py flush
```
