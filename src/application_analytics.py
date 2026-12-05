
import pandas as pd


def build_monthly_application_trend(applications):
    """
    Build a monthly count of submitted applications.

    Applications without a valid application_date are excluded.
    Returns a DataFrame with Month and Applications columns.
    """
    columns = ["Month", "Applications"]

    if not applications:
        return pd.DataFrame(columns=columns)

    records = []

    for application in applications:
        application_date = application.get("application_date")

        if not application_date:
            continue

        records.append({
            "application_date": application_date
        })

    if not records:
        return pd.DataFrame(columns=columns)

    dataframe = pd.DataFrame(records)

    dataframe["application_date"] = pd.to_datetime(
        dataframe["application_date"],
        errors="coerce"
    )

    dataframe = dataframe.dropna(subset=["application_date"])

    if dataframe.empty:
        return pd.DataFrame(columns=columns)

    dataframe["Month"] = (
        dataframe["application_date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_counts = (
        dataframe.groupby("Month")
        .size()
        .reset_index(name="Applications")
        .sort_values("Month")
        .reset_index(drop=True)
    )

    return monthly_counts[columns]


def build_application_outcome_summary(applications):
    """Calculate application outcome statistics."""
    total = len(applications)

    statuses = [
        (application.get("status") or "").strip().lower()
        for application in applications
    ]

    submitted_statuses = [
        "applied",
        "assessment",
        "interview",
        "offer",
        "rejected",
    ]

    submitted = sum(
        1 for status in statuses
        if status in submitted_statuses
    )

    interviews = statuses.count("interview") + statuses.count("offer")
    offers = statuses.count("offer")
    rejected = statuses.count("rejected")

    awaiting_decision = sum(
        1 for status in statuses
        if status in ["applied", "assessment", "interview"]
    )

    return {
        "total_tracked": total,
        "submitted": submitted,
        "interviews_and_offers": interviews,
        "offers": offers,
        "rejected": rejected,
        "awaiting_decision": awaiting_decision,
        "interview_rate": (
            interviews / submitted * 100 if submitted else 0
        ),
        "offer_rate": (
            offers / submitted * 100 if submitted else 0
        ),
        "rejection_rate": (
            rejected / submitted * 100 if submitted else 0
        ),
    }
