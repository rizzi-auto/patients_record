"""
Unit tests for CSV upload functionality in the Patient Records Management app.

This module verifies that:
- Valid CSV files upload successfully and create Patient/Visit records.
- Duplicate records are detected and skipped appropriately.
- Malformed or incomplete data rows are not imported.
- Multiple files can be uploaded in a single request.
- UI messages (via Django messages framework) reflect the import results.

Run with:
    python manage.py test records
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.messages import get_messages
from .models import Patient, Visit


class FileUploadTest(TestCase):
    """
    Test suite for validating CSV file upload functionality in the patient records app.
    Covers scenarios including valid uploads, duplicates, invalid data, and mixed uploads.
    """
    def setUp(self):
        """
        Initialize test client and define CSV content for valid, duplicate, and invalid data cases.
        """
        self.client = Client()
        self.upload_url = reverse('upload')
        self.valid_csv_data = (
            "mr_number,first_name,last_name,dob,date,reason\n"
            "101,John,Doe,1990-01-01,2024-01-01,Checkup\n"
            "102,Jane,Smith,1985-05-10,2024-01-02,Flu Shot\n"
        )

        self.duplicate_csv_data = (
            "mr_number,first_name,last_name,dob,date,reason\n"
            "101,John,Doe,1990-01-01,2024-01-01,Checkup\n"
        )

        self.invalid_csv_data = (
            "mr_number,first_name,last_name,dob,date,reason\n"
            "103,,Smith,1995-03-03,invalid_date,Missing Reason\n"
        )

    def create_csv_file(self, name, content):
        """
        Utility method to create an in-memory CSV file.
        """
        return SimpleUploadedFile(name, content.encode('utf-8'), content_type='text/csv')

    def test_single_valid_file_upload(self):
        """
        Ensure that a single valid CSV file uploads correctly and creates patient and visit records.
        """
        file = self.create_csv_file("valid.csv", self.valid_csv_data)
        response = self.client.post(
            self.upload_url, {'files': [file]}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Patient.objects.count(), 2) # pylint: disable=no-member
        self.assertEqual(Visit.objects.count(), 2)  # pylint: disable=no-member

    def test_multiple_valid_files_upload(self):
        """
        Ensure that uploading multiple valid files does not create duplicate records.
        """
        file1 = self.create_csv_file("file1.csv", self.valid_csv_data)
        file2 = self.create_csv_file(
            "file2.csv", self.valid_csv_data)
        response = self.client.post(
            self.upload_url, {'files': [file1, file2]}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Patient.objects.count(), 2)# pylint: disable=no-member
        self.assertEqual(Visit.objects.count(), 2)  # pylint: disable=no-member

    def test_duplicate_file_skipped(self):
        """
        Ensure that uploading a duplicate file does not create additional records
        and triggers a duplicate warning message.
        """
        file1 = self.create_csv_file("valid.csv", self.valid_csv_data)
        self.client.post(self.upload_url, {'files': [file1]}, follow=True)

        file2 = self.create_csv_file("duplicate.csv", self.duplicate_csv_data)
        response = self.client.post(
            self.upload_url, {'files': [file2]}, follow=True)

        self.assertEqual(Patient.objects.count(), 2) # pylint: disable=no-member
        self.assertEqual(Visit.objects.count(), 2)  # pylint: disable=no-member

        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("duplicates" in str(message) for message in messages))

    def test_invalid_rows_are_skipped(self):
        """
        Ensure that rows with missing fields or invalid data are skipped without creating records.
        """
        file = self.create_csv_file("invalid.csv", self.invalid_csv_data)
        self.client.post(
            self.upload_url, {'files': [file]}, follow=True)
        self.assertEqual(Patient.objects.count(), 0)  # pylint: disable=no-member
        self.assertEqual(Visit.objects.count(), 0)  # pylint: disable=no-member

    def test_mixed_files(self):
        """
        Ensure that when uploading one valid and one invalid file together,
        only the valid records are imported.
        """
        file1 = self.create_csv_file("valid.csv", self.valid_csv_data)
        file2 = self.create_csv_file("invalid.csv", self.invalid_csv_data)
        self.client.post(
            self.upload_url, {'files': [file1, file2]}, follow=True)
        self.assertEqual(Patient.objects.count(), 2) # pylint: disable=no-member
        self.assertEqual(Visit.objects.count(), 2)  # pylint: disable=no-member
