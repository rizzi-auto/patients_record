"""
This module contains views for handling patient records in a Django application.

It includes:

1. `patient_list`: Displays a list of all patient visits ordered by date.
2. `upload_file`: Handles the uploading of CSV files containing patient and visit data,
   processes the data, checks for duplicates, and saves the new records in the database.

The CSV files should contain the following columns:
- mr_number (Medical Record Number)
- first_name
- last_name
- dob (Date of Birth)
- date (Visit Date)
- reason (Visit Reason)

The `upload_file` view checks for missing or invalid data, 
skips duplicate rows, and provides appropriate feedback to the user.
"""

import io
import csv
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Patient, Visit


def patient_list(request):
    """
    Displays a list of all visits, ordered by visit date.

    Args:
        request: The HTTP request object.

    Returns:
        Rendered HTML response displaying patient visit records.
    """
    visits = Visit.objects.all().order_by('date')  # pylint: disable=no-member
    return render(request, 'records/patient_list.html', {'visits': visits})


def upload_file(request):
    """
    Handles the uploading and processing of CSV files containing patient visit data.

    The CSV file should contain columns: mr_number, first_name, last_name, dob, date, and reason. 
    It processes each row by checking for missing values, skipping duplicate records, and saving new 
    patient and visit data. If duplicates are found, it updates the message accordingly.

    Args:
        request: The HTTP request object.

    Returns:
        Redirect to the patient list view with a success, error, or warning message.
    """
    if request.method == 'POST' and request.FILES.getlist('files'):
        uploaded_files = request.FILES.getlist('files')

        duplicate_count = 0
        processed_count = 0

        for uploaded_file in uploaded_files:
            file_content = uploaded_file.read()
            decoded_file = io.StringIO(file_content.decode('utf-8'))
            csv_file = csv.DictReader(decoded_file)

            for row in csv_file:
                if not all(row.values()):
                    continue

                try:
                    visit_date = datetime.strptime(
                        row['date'], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    try:
                        visit_date = datetime.strptime(row['date'], '%Y-%m-%d')
                    except ValueError:
                        continue

                if Visit.objects.filter(  # pylint: disable=no-member
                    patient__mr_number=row['mr_number'],
                    date=visit_date,
                    reason=row['reason']
                ).exists():
                    duplicate_count += 1
                else:
                    patient, created = Patient.objects.get_or_create(  # pylint: disable=no-member
                        mr_number=row['mr_number'],
                        defaults={
                            'first_name': row['first_name'],
                            'last_name': row['last_name'],
                            'date_of_birth': row['dob']
                        },
                    )

                    Visit.objects.create( # pylint: disable=no-member
                        patient=patient,
                        date=visit_date,
                        reason=row['reason']
                    )

                    processed_count += 1

        if duplicate_count == 0:
            messages.success(
                request, 'File uploaded and data processed successfully!')

        elif processed_count == 0:
            messages.error(
                request, f'All {duplicate_count} rows were duplicates. No new data was processed.')

        elif duplicate_count != processed_count:
            messages.warning(
                request, f'{duplicate_count} row(s) were skipped as duplicates. The remaining {processed_count} row(s) were successfully processed.')

        return redirect('patient_list')

    return render(request, 'records/upload.html')
