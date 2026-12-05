
import csv
import io
from datetime import date

from src.application_filters import organize_applications


APPLICATION_EXPORT_FIELDS = [
    ("Job Title", "job_title"),
    ("Company", "company"),
    ("Status", "status"),
    ("Priority", "priority"),
    ("Date Added", "date_added"),
    ("Application Date", "application_date"),
    ("Application Deadline", "deadline"),
    ("Follow-up Date", "follow_up_date"),
    ("Job URL", "job_url"),
    ("Notes", "notes"),
    ("Last Updated", "last_updated"),
]


APPLICATION_ACTIVITY_FIELDS = [
    ("Job Title", "job_title"),
    ("Company", "company"),
    ("Current Status", "status"),
    ("Priority", "priority"),
    ("Event Type", "event_type"),
    ("Event Description", "description"),
    ("Event Date", "event_date"),
    ("Date Recorded", "created_at"),
]


def build_applications_csv(applications):
    """Build a CSV export from a collection of applications."""
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        label for label, field in APPLICATION_EXPORT_FIELDS
    ])

    for application in applications:
        row = []

        for label, field in APPLICATION_EXPORT_FIELDS:
            value = application.get(field)

            if value is None:
                value = ""

            if field == "company" and not value:
                value = "Company not provided"

            if field == "priority" and not value:
                value = "Medium"

            row.append(value)

        writer.writerow(row)

    return output.getvalue()


def build_filtered_applications_csv(
    applications,
    search_term="",
    status_filter="All Statuses",
    priority_filter="All Priorities",
    deadline_filter="All Deadlines",
    sort_by="Date Added",
    descending=True,
    today=None,
):
    """Filter and sort applications before creating their CSV export."""
    filtered_applications = organize_applications(
        applications,
        search_term=search_term,
        status_filter=status_filter,
        priority_filter=priority_filter,
        deadline_filter=deadline_filter,
        sort_by=sort_by,
        descending=descending,
        today=today,
    )

    return build_applications_csv(filtered_applications)


def build_application_export_summary(applications, export_date=None):
    """Generate metadata and status statistics for an export."""
    export_date = export_date or date.today()

    status_counts = {}

    for application in applications:
        status = application.get("status") or "Unknown"
        status_counts[status] = status_counts.get(status, 0) + 1

    companies = {
        (application.get("company") or "").strip().casefold()
        for application in applications
        if (application.get("company") or "").strip()
    }

    return {
        "export_date": export_date.isoformat(),
        "total_applications": len(applications),
        "unique_companies": len(companies),
        "status_counts": status_counts,
    }


def build_application_activity_csv(applications, history_by_application):
    """Build a CSV report containing recorded application activity."""
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        label for label, field in APPLICATION_ACTIVITY_FIELDS
    ])

    for application in applications:
        application_id = application.get("id")
        history_records = history_by_application.get(application_id, [])

        for event in history_records:
            row = []

            for label, field in APPLICATION_ACTIVITY_FIELDS:
                if field in application:
                    value = application.get(field)
                else:
                    value = event.get(field)

                if value is None:
                    value = ""

                if field == "company" and not value:
                    value = "Company not provided"

                if field == "priority" and not value:
                    value = "Medium"

                row.append(value)

            writer.writerow(row)

    return output.getvalue()
