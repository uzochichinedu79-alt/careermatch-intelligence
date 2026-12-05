
from datetime import date, datetime, timedelta


def search_applications(applications, search_term):
    """Search applications by job title, company, or notes."""
    search_term = (search_term or "").strip().casefold()

    if not search_term:
        return list(applications)

    return [
        application
        for application in applications
        if any(
            search_term in str(application.get(field) or "").casefold()
            for field in ("job_title", "company", "notes")
        )
    ]


def _parse_sort_date(value):
    """Convert supported date strings into date objects."""
    if not value:
        return None

    try:
        return datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        ).date()
    except (ValueError, TypeError):
        try:
            return date.fromisoformat(str(value))
        except (ValueError, TypeError):
            return None


def sort_applications(applications, sort_by="Date Added",
                      descending=True):
    """Sort applications by date, keeping missing dates last."""
    sort_fields = {
        "Date Added": "date_added",
        "Application Date": "application_date",
        "Deadline": "deadline",
    }

    if sort_by not in sort_fields:
        raise ValueError(f"Unsupported sort option: {sort_by}")

    field = sort_fields[sort_by]
    dated = []
    undated = []

    for application in applications:
        parsed_date = _parse_sort_date(application.get(field))

        if parsed_date is None:
            undated.append(application)
        else:
            dated.append((parsed_date, application))

    dated.sort(key=lambda item: item[0], reverse=descending)

    return [item[1] for item in dated] + undated


def filter_applications_by_deadline(
    applications,
    deadline_filter="All Deadlines",
    today=None,
):
    """Filter applications according to their deadline status."""
    today = today or date.today()

    valid_filters = {
        "All Deadlines",
        "No Deadline",
        "Overdue",
        "Due Today",
        "Due Within 7 Days",
        "Due Later",
    }

    if deadline_filter not in valid_filters:
        raise ValueError(
            f"Unsupported deadline filter: {deadline_filter}"
        )

    if deadline_filter == "All Deadlines":
        return list(applications)

    results = []

    for application in applications:
        deadline = _parse_sort_date(application.get("deadline"))

        if deadline_filter == "No Deadline":
            matches = deadline is None
        elif deadline_filter == "Overdue":
            matches = deadline is not None and deadline < today
        elif deadline_filter == "Due Today":
            matches = deadline == today
        elif deadline_filter == "Due Within 7 Days":
            matches = (
                deadline is not None
                and today < deadline <= today + timedelta(days=7)
            )
        else:
            matches = (
                deadline is not None
                and deadline > today + timedelta(days=7)
            )

        if matches:
            results.append(application)

    return results


def organize_applications(
    applications,
    search_term="",
    status_filter="All Statuses",
    priority_filter="All Priorities",
    deadline_filter="All Deadlines",
    sort_by="Date Added",
    descending=True,
    today=None,
):
    """Combine application search, filters, and sorting."""
    results = search_applications(applications, search_term)

    if status_filter != "All Statuses":
        results = [
            application for application in results
            if application.get("status") == status_filter
        ]

    if priority_filter != "All Priorities":
        results = [
            application for application in results
            if (application.get("priority") or "Medium")
            == priority_filter
        ]

    results = filter_applications_by_deadline(
        results,
        deadline_filter=deadline_filter,
        today=today,
    )

    return sort_applications(
        results,
        sort_by=sort_by,
        descending=descending,
    )
