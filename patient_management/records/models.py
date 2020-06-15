"""
models.py

Defines the data models for the Patient Records Management system.
Includes:
- Patient: Stores basic information about patients.
- Visit: Stores visit details related to each patient.

These models are used for importing and managing patient and visit data via CSV uploads.
"""

from django.db import models


class Patient(models.Model):
    """
    Model representing a patient in the healthcare system.
    Each patient has a unique medical record (MR) number.
    """
    mr_number = models.IntegerField(
        unique=True, help_text="Unique Medical Record Number")
    first_name = models.CharField(
        max_length=100, help_text="First name of the patient")
    last_name = models.CharField(
        max_length=100, help_text="Last name of the patient")
    date_of_birth = models.DateField(
        null=True, blank=True, help_text="Date of birth (optional)")

    def __str__(self):
        """Returns a human-readable representation of the patient."""
        return f"{self.first_name} {self.last_name} ({self.mr_number})"


class Visit(models.Model):
    """
    Model representing a medical visit/appointment for a patient.
    Each visit is linked to a patient and includes a timestamp and reason.
    """
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, help_text="Patient associated with the visit")
    date = models.DateTimeField(help_text="Date and time of the visit")
    reason = models.TextField(help_text="Reason for the visit")

    def __str__(self):
        """Returns a string showing patient name and visit date."""
        # pylint: disable=no-member
        return f"{self.patient.first_name} {self.patient.last_name} - {self.date}"
