
import streamlit as st
import csv
import io
import pandas as pd
from datetime import datetime, timedelta, date

from src.database import (
    create_tables,
    get_user_skills,
    add_skill,
    update_skill,
    delete_skill,
    add_job,
    get_all_jobs,
    search_jobs,
    get_jobs_for_comparison,
    rank_jobs_for_comparison,
    save_job_requirements,
    get_job_requirements,
    save_match_result,
    get_match_history,
    delete_all_match_history,
    add_job_application,
    get_job_applications,
    update_job_application,
    update_application_follow_up,
    update_application_priority,
    update_application_deadline,
    add_application_history,
    get_application_history,
    delete_application_history,
)

from src.skills_extractor import extract_all_skills
from src.recommendations import generate_full_report, get_match_label
from src.application_filters import organize_applications
from src.application_analytics import (
    build_monthly_application_trend,
    build_application_outcome_summary,
)
st.set_page_config(
    page_title="CareerMatch Intelligence",
    page_icon="🎯",
    layout="wide",
)

create_tables()


def parse_analysis_date(date_value):
    if not date_value:
        return None
    try:
        return datetime.fromisoformat(
            str(date_value).replace("Z", "+00:00")
        ).date()
    except (ValueError, TypeError):
        return None


def parse_follow_up_date(date_value):
    if not date_value:
        return None
    try:
        return date.fromisoformat(str(date_value))
    except (ValueError, TypeError):
        return None


def parse_deadline_date(date_value):
    if not date_value:
        return None
    try:
        return date.fromisoformat(str(date_value))
    except (ValueError, TypeError):
        return None


st.sidebar.title("🎯 CareerMatch Intelligence")
st.sidebar.caption("Your job matching and application management workspace")

page = st.sidebar.radio(
    "Go to",
    [
        "Home",
        "My Skills",
        "Analyze a Job",
        "Job Comparison",
        "Application Tracker",
        "Match History",
    ],
)


# HOME PAGE
if page == "Home":
    st.title("🎯 CareerMatch Intelligence")
    st.subheader(
        "Explainable Job Matching & Career Application Management Platform"
    )
    st.write(
        """
        Make more informed career decisions with a platform that helps you
        evaluate job opportunities against your skills and experience.

        Analyze job descriptions, identify matching skills, uncover skill
        gaps, compare opportunities, and manage your job applications
        throughout the recruitment process.
        """
    )
    st.divider()
    st.header("Platform Features")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("1. Skills Profile")
        st.write(
            "Build and manage your personal skills profile, "
            "including your proficiency levels."
        )

    with col2:
        st.subheader("2. Explainable Job Matching")
        st.write(
            "Analyze job descriptions, identify required skills, "
            "and understand your match results."
        )

    with col3:
        st.subheader("3. Career Management")
        st.write(
            "Compare opportunities, track applications, "
            "monitor deadlines, and review your progress."
        )

    st.divider()
    st.info(
        "Get started by building your personal skills profile "
        "under My Skills."
    )


# MY SKILLS PAGE
elif page == "My Skills":
    st.title("My Skills")
    st.write("View and manage your personal skills profile.")
    st.subheader("Add a New Skill")

    with st.form("add_skill_form"):
        skill_name = st.text_input("Skill Name")
        proficiency = st.selectbox(
            "Proficiency Level",
            ["Beginner", "Intermediate", "Advanced", "Expert"],
        )
        submitted = st.form_submit_button("Add Skill")

        if submitted:
            if skill_name.strip():
                success = add_skill(skill_name.strip(), proficiency)
                if success:
                    st.success(f"{skill_name} added successfully!")
                    st.rerun()
                else:
                    st.warning("This skill already exists in your profile.")
            else:
                st.error("Please enter a skill name.")

    st.divider()
    skills = get_user_skills()

    if skills:
        st.subheader("Your Saved Skills")

        for skill in skills:
            with st.expander(skill["skill_name"]):
                with st.form(f"edit_skill_{skill['id']}"):
                    updated_name = st.text_input(
                        "Skill Name",
                        value=skill["skill_name"],
                    )
                    proficiency_options = [
                        "Beginner", "Intermediate", "Advanced", "Expert"
                    ]
                    current_proficiency = skill["proficiency"]
                    selected_index = (
                        proficiency_options.index(current_proficiency)
                        if current_proficiency in proficiency_options
                        else 0
                    )
                    updated_proficiency = st.selectbox(
                        "Proficiency Level",
                        proficiency_options,
                        index=selected_index,
                    )
                    update_submitted = st.form_submit_button("Save Changes")

                    if update_submitted:
                        if not updated_name.strip():
                            st.error("Skill name cannot be empty.")
                        else:
                            success = update_skill(
                                skill["id"],
                                updated_name.strip(),
                                updated_proficiency,
                            )
                            if success:
                                st.success("Skill updated successfully!")
                                st.rerun()
                            else:
                                st.error(
                                    "Could not update skill. "
                                    "Check whether the name already exists."
                                )

                if st.button(
                    f"Delete {skill['skill_name']}",
                    key=f"delete_skill_{skill['id']}",
                ):
                    if delete_skill(skill["id"]):
                        st.success("Skill deleted successfully!")
                        st.rerun()
                    else:
                        st.error("Could not delete skill.")
    else:
        st.info("You haven't added any skills yet.")


# ANALYZE A JOB PAGE
elif page == "Analyze a Job":
    st.title("Analyze a Job")
    st.write(
        "Save job vacancies and compare their requirements with your skills."
    )
    st.divider()
    st.subheader("Add a New Job")

    with st.form("job_analysis_form"):
        job_title = st.text_input(
            "Job Title",
            placeholder="e.g. Junior Python Developer",
        )
        company = st.text_input(
            "Company Name",
            placeholder="e.g. Example Technologies",
        )
        job_description = st.text_area(
            "Paste Job Description",
            placeholder="Paste the full job description here...",
            height=300,
        )
        submitted = st.form_submit_button("Save and Extract Skills")

        if submitted:
            if not job_title.strip():
                st.error("Please enter the job title.")
            elif not job_description.strip():
                st.error("Please paste the job description.")
            else:
                job_id = add_job(
                    job_title.strip(),
                    company.strip(),
                    job_description.strip(),
                )
                extracted_skills = extract_all_skills(
                    job_description.strip()
                )
                requirements_saved = save_job_requirements(
                    job_id,
                    extracted_skills["all_skills"],
                )
                if requirements_saved:
                    st.success(
                        f"Job and requirements saved successfully! "
                        f"Job ID: {job_id}"
                    )
                else:
                    st.error(
                        "The job was saved, but its requirements "
                        "could not be saved."
                    )

    st.divider()
    st.subheader("Your Saved Jobs")
    st.text_input(
        "Search Saved Jobs",
        placeholder="Search by job title, company, or description...",
        key="saved_jobs_search",
    )
    all_saved_jobs = get_all_jobs()

    if all_saved_jobs:
        company_options = sorted({
            job["company"].strip()
            for job in all_saved_jobs
            if job["company"] and job["company"].strip()
        })
        title_options = sorted({
            job["job_title"].strip()
            for job in all_saved_jobs
            if job["job_title"] and job["job_title"].strip()
        })

        filter_col1, filter_col2 = st.columns(2)
        with filter_col1:
            selected_company = st.selectbox(
                "Filter by Company",
                ["All Companies"] + company_options,
            )
        with filter_col2:
            selected_title = st.selectbox(
                "Filter by Job Title",
                ["All Job Titles"] + title_options,
            )

        search_term = st.session_state.get(
            "saved_jobs_search", ""
        ).strip()
        filtered_jobs = search_jobs(search_term)

        if selected_company != "All Companies":
            filtered_jobs = [
                job for job in filtered_jobs
                if job["company"] == selected_company
            ]
        if selected_title != "All Job Titles":
            filtered_jobs = [
                job for job in filtered_jobs
                if job["job_title"] == selected_title
            ]

        st.caption(
            f"Showing {len(filtered_jobs)} of "
            f"{len(all_saved_jobs)} saved job(s)."
        )

        if filtered_jobs:
            job_options = {
                (
                    f"{job['job_title']} - "
                    f"{job['company'] or 'Company not provided'} "
                    f"(ID: {job['id']})"
                ): job["id"]
                for job in filtered_jobs
            }
            selected_job_label = st.selectbox(
                "Select a job to analyze",
                list(job_options.keys()),
            )
            selected_job_id = job_options[selected_job_label]
            job_requirements = get_job_requirements(selected_job_id)

            st.subheader("Selected Job Requirements")
            if job_requirements:
                required_skills = [
                    item["skill_name"] for item in job_requirements
                ]
                st.write(", ".join(required_skills))
                st.metric("Total Required Skills", len(required_skills))
            else:
                required_skills = []
                st.warning("No extracted requirements found for this job.")

            st.divider()
            st.subheader("Your Personal Skills Profile")
            user_skills = get_user_skills()

            if user_skills:
                user_skill_names = [
                    skill["skill_name"] for skill in user_skills
                ]
                st.write(", ".join(user_skill_names))
                st.metric(
                    "Total Skills in Your Profile",
                    len(user_skill_names),
                )
            else:
                user_skill_names = []
                st.warning(
                    "Your skills profile is empty. "
                    "Add skills under My Skills before matching."
                )

            st.divider()
            st.subheader("Skills Comparison")

            if st.button("Analyze My Job Match", type="primary"):
                if not user_skill_names:
                    st.warning("Add skills to your profile before matching.")
                elif not required_skills:
                    st.warning(
                        "This job has no saved requirements to compare."
                    )
                else:
                    report = generate_full_report(
                        user_skill_names,
                        required_skills,
                    )
                    saved_result_id = save_match_result(
                        selected_job_id,
                        report,
                    )
                    st.session_state["comparison_result"] = {
                        "job_id": selected_job_id,
                        "report": report,
                        "saved_result_id": saved_result_id,
                    }
                    if saved_result_id:
                        st.success("Match report saved to your history!")
                    else:
                        st.warning(
                            "Match report generated, but could not be "
                            "saved to history."
                        )

            comparison_result = st.session_state.get("comparison_result")
            if (
                comparison_result
                and comparison_result["job_id"] == selected_job_id
            ):
                report = comparison_result["report"]
                st.divider()
                st.subheader("Your Job Match Report")
                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Match Score", f"{report['match_score']}%")
                with col2:
                    st.metric("Match Category", report["match_label"])

                st.progress(min(report["match_score"] / 100, 1.0))
                st.divider()
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**Matched Skills**")
                    if report["matched_skills"]:
                        for skill in report["matched_skills"]:
                            st.success(skill)
                    else:
                        st.info("No matching skills found.")

                with col2:
                    st.markdown("**Missing Skills**")
                    if report["missing_skills"]:
                        for skill in report["missing_skills"]:
                            st.warning(skill)
                    else:
                        st.success("No missing skills!")
        else:
            st.info("No saved jobs match your search and filter settings.")
    else:
        st.info("You haven't saved any jobs yet.")


# JOB COMPARISON PAGE
elif page == "Job Comparison":
    st.title("⚖️ Job Comparison")
    st.write(
        """
        Compare saved job vacancies side by side to identify
        differences in requirements, match scores, and skill gaps.
        """
    )
    st.divider()
    all_jobs = get_all_jobs()

    if len(all_jobs) < 2:
        st.info(
            "You need at least two saved jobs to use Job Comparison. "
            "Save more jobs under Analyze a Job first."
        )
    else:
        job_options = {
            (
                f"{job['job_title']} — "
                f"{job['company'] or 'Company not provided'} "
                f"(ID: {job['id']})"
            ): job["id"]
            for job in all_jobs
        }
        st.subheader("Select Jobs to Compare")
        selected_labels = st.multiselect(
            "Choose between 2 and 4 saved jobs",
            options=list(job_options.keys()),
            max_selections=4,
            help="Select at least two jobs to compare.",
        )
        selected_ids = [job_options[label] for label in selected_labels]

        if len(selected_ids) < 2:
            st.info("Select at least two jobs to see the comparison.")
        else:
            comparison_jobs = rank_jobs_for_comparison(selected_ids)

            if len(comparison_jobs) < 2:
                st.warning(
                    "Could not retrieve enough saved jobs for comparison."
                )
            else:
                st.divider()
                st.subheader("Job Overview")
                comparison_columns = st.columns(len(comparison_jobs))

                for column, job in zip(
                    comparison_columns, comparison_jobs
                ):
                    with column:
                        st.markdown(f"### {job['job_title']}")
                        st.write(job["company"] or "Company not provided")
                        st.caption(f"Saved: {job['date_added']}")

                st.divider()
                st.subheader("🏆 Job Comparison Insights")
                analyzed_jobs = [
                    job for job in comparison_jobs if job["is_analyzed"]
                ]

                if analyzed_jobs:
                    best_job = analyzed_jobs[0]
                    lowest_gap_job = min(
                        analyzed_jobs,
                        key=lambda job: job["missing_skill_count"],
                    )
                    most_matched_job = max(
                        analyzed_jobs,
                        key=lambda job: job["matched_skill_count"],
                    )
                    st.success(
                        f"**Strongest Overall Match: {best_job['job_title']}** "
                        f"at {best_job['company'] or 'Company not provided'}. "
                        f"It ranks first with a "
                        f"{best_job['ranking_score']:.1f}% match score."
                    )
                    insight_col1, insight_col2, insight_col3 = st.columns(3)

                    with insight_col1:
                        st.metric(
                            "Best Overall Match",
                            best_job["job_title"],
                            f"{best_job['ranking_score']:.1f}% match",
                        )
                    with insight_col2:
                        st.metric(
                            "Smallest Skills Gap",
                            lowest_gap_job["job_title"],
                            f"{lowest_gap_job['missing_skill_count']} missing skills",
                        )
                    with insight_col3:
                        st.metric(
                            "Most Matched Skills",
                            most_matched_job["job_title"],
                            f"{most_matched_job['matched_skill_count']} matched skills",
                        )

                    st.markdown("**Automatic Comparison Verdict**")
                    if len(analyzed_jobs) == 1:
                        st.info(
                            "Only one selected job has been analyzed. "
                            "Analyze the other jobs to get a meaningful "
                            "ranking across all selected opportunities."
                        )
                    elif best_job["ranking_score"] >= 80:
                        st.success(
                            "Your strongest-ranked opportunity is a strong "
                            "match. Consider prioritizing this application "
                            "while reviewing any remaining skill gaps."
                        )
                    elif best_job["ranking_score"] >= 60:
                        st.info(
                            "Your strongest-ranked opportunity is a "
                            "reasonable match. Strengthening the missing "
                            "skills could improve your competitiveness."
                        )
                    else:
                        st.warning(
                            "Even your strongest-ranked opportunity has "
                            "a relatively low match score. Review the "
                            "missing skills before prioritizing these roles."
                        )

                    st.markdown("**Ranking of Analyzed Jobs**")
                    ranking_data = [
                        {
                            "Rank": job["comparison_rank"],
                            "Job Title": job["job_title"],
                            "Company": job["company"] or "Not provided",
                            "Match Score": f"{job['ranking_score']:.1f}%",
                            "Skill Coverage": f"{job['skill_coverage']:.1f}%",
                            "Matched Skills": job["matched_skill_count"],
                            "Missing Skills": job["missing_skill_count"],
                        }
                        for job in analyzed_jobs
                    ]
                    st.dataframe(
                        pd.DataFrame(ranking_data),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info(
                        "None of the selected jobs has a saved match report. "
                        "Analyze at least one job under Analyze a Job to "
                        "generate comparison insights."
                    )

                unanalyzed_jobs = [
                    job for job in comparison_jobs if not job["is_analyzed"]
                ]
                if unanalyzed_jobs:
                    st.caption(
                        "Not yet analyzed: "
                        + ", ".join(
                            job["job_title"] for job in unanalyzed_jobs
                        )
                    )

                st.divider()
                st.subheader("Export Comparison Report")
                csv_buffer = io.StringIO()
                csv_writer = csv.writer(csv_buffer)
                csv_writer.writerow([
                    "Comparison Rank", "Job Title", "Company", "Match Score",
                    "Match Category", "Skill Coverage", "Matched Skill Count",
                    "Missing Skill Count", "Total Required Skills",
                    "Matched Skills", "Missing Skills",
                ])

                for job in comparison_jobs:
                    latest_match = job["latest_match"]
                    if latest_match:
                        match_score = latest_match["match_score"]
                        match_category = get_match_label(match_score)
                        matched_skills = latest_match["matched_skills"] or []
                        missing_skills = latest_match["missing_skills"] or []
                        skill_coverage = job["skill_coverage"]
                        matched_count = job["matched_skill_count"]
                        missing_count = job["missing_skill_count"]
                    else:
                        match_score = ""
                        match_category = "Not analyzed"
                        matched_skills = []
                        missing_skills = []
                        skill_coverage = ""
                        matched_count = 0
                        missing_count = 0

                    csv_writer.writerow([
                        job["comparison_rank"],
                        job["job_title"],
                        job["company"] or "Company not provided",
                        match_score,
                        match_category,
                        skill_coverage,
                        matched_count,
                        missing_count,
                        len(job["requirements"]),
                        ", ".join(matched_skills),
                        ", ".join(missing_skills),
                    ])

                st.download_button(
                    label="📥 Download Job Comparison Report as CSV",
                    data=csv_buffer.getvalue(),
                    file_name="job_comparison_report.csv",
                    mime="text/csv",
                )

                st.divider()
                st.subheader("Match Score Comparison")
                score_columns = st.columns(len(comparison_jobs))

                for column, job in zip(score_columns, comparison_jobs):
                    with column:
                        latest_match = job["latest_match"]
                        if latest_match:
                            score = latest_match["match_score"]
                            st.metric(
                                "Latest Match Score",
                                f"{score:.1f}%",
                                delta=get_match_label(score),
                            )
                            st.progress(min(max(score / 100, 0.0), 1.0))
                            st.caption(
                                f"Analyzed: {latest_match['analysis_date']}"
                            )
                        else:
                            st.metric("Latest Match Score", "Not analyzed")
                            st.caption(
                                "Analyze this job under Analyze a Job."
                            )

                st.divider()
                st.subheader("Required Skills Comparison")
                all_required_skills = sorted({
                    requirement["skill_name"]
                    for job in comparison_jobs
                    for requirement in job["requirements"]
                })

                if all_required_skills:
                    requirements_data = {"Skill": all_required_skills}
                    for job in comparison_jobs:
                        job_name = (
                            f"{job['job_title']} "
                            f"({job['company'] or 'No company'})"
                        )
                        job_skill_names = {
                            requirement["skill_name"].lower()
                            for requirement in job["requirements"]
                        }
                        requirements_data[job_name] = [
                            "Required" if skill.lower() in job_skill_names
                            else "—"
                            for skill in all_required_skills
                        ]

                    st.dataframe(
                        pd.DataFrame(requirements_data),
                        use_container_width=True,
                        hide_index=True,
                    )
                    requirement_counts = st.columns(len(comparison_jobs))
                    for column, job in zip(
                        requirement_counts, comparison_jobs
                    ):
                        with column:
                            st.metric(
                                f"{job['job_title']}: Required Skills",
                                len(job["requirements"]),
                            )
                else:
                    st.info(
                        "No extracted requirements were found "
                        "for the selected jobs."
                    )

                st.divider()
                st.subheader("Matched Skills Comparison")
                matched_skill_union = sorted({
                    skill
                    for job in comparison_jobs
                    if job["latest_match"]
                    for skill in job["latest_match"]["matched_skills"]
                })

                if matched_skill_union:
                    matched_data = {"Skill": matched_skill_union}
                    for job in comparison_jobs:
                        job_name = (
                            f"{job['job_title']} "
                            f"({job['company'] or 'No company'})"
                        )
                        job_matched = (
                            {
                                skill.lower()
                                for skill in job["latest_match"]["matched_skills"]
                            }
                            if job["latest_match"] else set()
                        )
                        matched_data[job_name] = [
                            "Matched" if skill.lower() in job_matched else "—"
                            for skill in matched_skill_union
                        ]
                    st.dataframe(
                        pd.DataFrame(matched_data),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info(
                        "No matched skills are available yet. "
                        "Analyze the selected jobs first."
                    )

                st.divider()
                st.subheader("Missing Skills Comparison")
                missing_skill_union = sorted({
                    skill
                    for job in comparison_jobs
                    if job["latest_match"]
                    for skill in job["latest_match"]["missing_skills"]
                })

                if missing_skill_union:
                    missing_data = {"Skill": missing_skill_union}
                    for job in comparison_jobs:
                        job_name = (
                            f"{job['job_title']} "
                            f"({job['company'] or 'No company'})"
                        )
                        job_missing = (
                            {
                                skill.lower()
                                for skill in job["latest_match"]["missing_skills"]
                            }
                            if job["latest_match"] else set()
                        )
                        missing_data[job_name] = [
                            "Missing" if skill.lower() in job_missing else "—"
                            for skill in missing_skill_union
                        ]
                    st.dataframe(
                        pd.DataFrame(missing_data),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.success(
                        "No missing skills recorded for these jobs."
                    )

                st.divider()
                st.subheader("Comparison Summary")
                summary_columns = st.columns(len(comparison_jobs))

                for column, job in zip(summary_columns, comparison_jobs):
                    with column:
                        st.markdown(f"**{job['job_title']}**")
                        st.write(
                            f"Required skills: {len(job['requirements'])}"
                        )
                        if job["latest_match"]:
                            latest_match = job["latest_match"]
                            st.write(
                                "Matched skills: "
                                f"{len(latest_match['matched_skills'])}"
                            )
                            st.write(
                                "Missing skills: "
                                f"{len(latest_match['missing_skills'])}"
                            )
                        else:
                            st.write("Match analysis: Not available")


# APPLICATION TRACKER PAGE
elif page == "Application Tracker":
    st.title("📋 Application Tracker")
    st.write(
        "Keep track of the jobs you want to apply for and the "
        "applications you have already submitted."
    )

    application_statuses = [
        "Wishlist", "Applied", "Assessment",
        "Interview", "Offer", "Rejected",
    ]
    history_event_types = [
        "Application Submitted",
        "Assessment",
        "Interview",
        "Follow-up",
        "Status Update",
        "Recruiter Contact",
        "Other",
    ]

    st.divider()
    applications = get_job_applications()
    all_jobs = get_all_jobs()
    tracked_job_ids = {
        application["job_id"] for application in applications
    }
    available_jobs = [
        job for job in all_jobs if job["id"] not in tracked_job_ids
    ]

    st.subheader("Add a Job to Your Application Tracker")

    if available_jobs:
        application_job_options = {
            (
                f"{job['job_title']} — "
                f"{job['company'] or 'Company not provided'} "
                f"(ID: {job['id']})"
            ): job["id"]
            for job in available_jobs
        }

        with st.form("add_job_application_form"):
            selected_application_job = st.selectbox(
                "Select a saved job",
                list(application_job_options.keys()),
            )
            application_url = st.text_input(
                "Job Application URL",
                placeholder="https://example.com/careers/job",
            )
            application_notes = st.text_area(
                "Notes",
                placeholder="Add deadlines, contact details, or other notes...",
            )
            add_application_submitted = st.form_submit_button(
                "Add to Application Tracker"
            )

            if add_application_submitted:
                selected_job_id = application_job_options[
                    selected_application_job
                ]
                application_id = add_job_application(
                    job_id=selected_job_id,
                    status="Wishlist",
                    job_url=application_url.strip(),
                    notes=application_notes.strip(),
                )
                if application_id:
                    st.success("Job added to your Application Tracker!")
                    add_application_history(
                        application_id,
                        "Job Added",
                        "Job added to the Application Tracker.",
                        date.today().isoformat(),
                    )
                    st.rerun()
                else:
                    st.error(
                        "Could not add this job. It may already be "
                        "in your Application Tracker."
                    )
    else:
        if all_jobs:
            st.info(
                "All your saved jobs are already in the Application Tracker."
            )
        else:
            st.info(
                "You haven't saved any jobs yet. Add jobs under "
                "Analyze a Job before tracking them here."
            )

    st.divider()
    st.subheader("Your Application Tracker Dashboard")
    applications = get_job_applications()

    if applications:
        total_applications = len(applications)
        status_counts = {
            status: sum(
                1 for application in applications
                if application["status"] == status
            )
            for status in application_statuses
        }
        wishlist_count = status_counts["Wishlist"]
        applied_count = status_counts["Applied"]
        interview_count = status_counts["Interview"]
        offer_count = status_counts["Offer"]
        submitted_count = total_applications - wishlist_count
        interview_and_offer_count = interview_count + offer_count

        application_rate = (
            submitted_count / total_applications * 100
            if total_applications else 0
        )
        interview_rate = (
            interview_and_offer_count / submitted_count * 100
            if submitted_count else 0
        )
        offer_rate = (
            offer_count / submitted_count * 100
            if submitted_count else 0
        )

        st.markdown("**Overall Tracking Statistics**")
        summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)

        with summary_col1:
            st.metric("Total Tracked Jobs", total_applications)
        with summary_col2:
            st.metric("Applications Submitted", submitted_count)
        with summary_col3:
            st.metric("Interview Progress", interview_and_offer_count)
        with summary_col4:
            st.metric("Offers Received", offer_count)

        st.divider()
        st.markdown("**Application Status Breakdown**")
        status_columns = st.columns(3)

        for index, status in enumerate(application_statuses):
            with status_columns[index % 3]:
                st.metric(status, status_counts[status])

        st.divider()
        st.subheader("Application Status Distribution")
        status_chart_data = pd.DataFrame({
            "Status": application_statuses,
            "Number of Jobs": [
                status_counts[status] for status in application_statuses
            ],
        })
        st.bar_chart(
            status_chart_data,
            x="Status",
            y="Number of Jobs",
        )

        st.divider()
        st.subheader("Applications Submitted Over Time")

        monthly_trend = build_monthly_application_trend(applications)

        if not monthly_trend.empty:
            st.line_chart(
                monthly_trend,
                x="Month",
                y="Applications",
            )

            total_dated_applications = int(
                monthly_trend["Applications"].sum()
            )
            st.caption(
                f"Showing {total_dated_applications} applications "
                f"across {len(monthly_trend)} month(s), based on "
                "their recorded application dates."
            )
        else:
            st.info(
                "No valid application dates are available yet. "
                "Add application dates to your tracked jobs to see "
                "your monthly application trend."
            )

                # APPLICATION OUTCOME ANALYTICS
        st.divider()
        st.subheader("Application Outcome Analytics")

        outcome_summary = build_application_outcome_summary(applications)

        outcome_col1, outcome_col2, outcome_col3, outcome_col4 = st.columns(4)

        with outcome_col1:
            st.metric(
                "Interview Rate",
                f"{outcome_summary['interview_rate']:.1f}%",
            )

        with outcome_col2:
            st.metric(
                "Offer Rate",
                f"{outcome_summary['offer_rate']:.1f}%",
            )

        with outcome_col3:
            st.metric(
                "Rejection Rate",
                f"{outcome_summary['rejection_rate']:.1f}%",
            )

        with outcome_col4:
            st.metric(
                "Awaiting Decision",
                outcome_summary["awaiting_decision"],
            )

        st.divider()
        st.markdown("**Outcome Summary**")

        outcome_detail_col1, outcome_detail_col2, outcome_detail_col3 = (
            st.columns(3)
        )

        with outcome_detail_col1:
            st.metric(
                "Submitted Applications",
                outcome_summary["submitted"],
            )

        with outcome_detail_col2:
            st.metric(
                "Interviews and Offers",
                outcome_summary["interviews_and_offers"],
            )

        with outcome_detail_col3:
            st.metric(
                "Rejected Applications",
                outcome_summary["rejected"],
            )

        st.caption(
            "Interview Rate = applications reaching the interview or offer "
            "stage ÷ submitted applications. Offer Rate = offers ÷ submitted "
            "applications. Rejection Rate = rejected applications ÷ "
            "submitted applications. Wishlist jobs are excluded."
        )
        conversion_col1, conversion_col2, conversion_col3 = st.columns(3)

        with conversion_col1:
            st.metric("Application Rate", f"{application_rate:.1f}%")
        with conversion_col2:
            st.metric("Interview Rate", f"{interview_rate:.1f}%")
        with conversion_col3:
            st.metric("Offer Rate", f"{offer_rate:.1f}%")

        st.caption(
            "Application Rate = submitted applications ÷ all tracked jobs. "
            "Interview Rate = interviews and offers ÷ submitted applications. "
            "Offer Rate = offers ÷ submitted applications. "
            "These are based on each job's current status."
        )

        today = date.today()

        # UPCOMING APPLICATION DEADLINES
        st.divider()
        st.subheader("⏳ Upcoming Application Deadlines")
        upcoming_deadlines = []

        for application in applications:
            deadline_date = parse_deadline_date(
                application.get("deadline")
            )
            if deadline_date and deadline_date >= today:
                upcoming_deadlines.append((deadline_date, application))

        upcoming_deadlines.sort(key=lambda item: item[0])

        if upcoming_deadlines:
            st.caption(
                f"You have {len(upcoming_deadlines)} upcoming "
                "application deadline(s), ordered by date."
            )

            for deadline_date, application in upcoming_deadlines:
                days_until = (deadline_date - today).days

                timing_label = (
                    "Due today" if days_until == 0
                    else "Due tomorrow" if days_until == 1
                    else f"Due in {days_until} days"
                )

                company_name = (
                    application["company"] or "Company not provided"
                )

                with st.container(border=True):
                    deadline_col1, deadline_col2 = st.columns([3, 1])

                    with deadline_col1:
                        st.markdown(f"**{application['job_title']}**")
                        st.write(company_name)
                        st.caption(
                            f"Status: {application['status']} | "
                            f"Priority: {application.get('priority') or 'Medium'}"
                        )

                    with deadline_col2:
                        st.metric(
                            "Deadline",
                            deadline_date.strftime("%d %b %Y"),
                        )
                        st.caption(timing_label)
        else:
            st.info("No upcoming application deadlines have been set.")

        # OVERDUE APPLICATION DEADLINES
        st.divider()
        st.subheader("🚨 Expired Application Deadlines")
        expired_deadlines = []

        for application in applications:
            deadline_date = parse_deadline_date(
                application.get("deadline")
            )

            if (
                deadline_date
                and deadline_date < today
                and application["status"] not in ["Rejected", "Offer"]
            ):
                days_overdue = (today - deadline_date).days
                expired_deadlines.append(
                    (deadline_date, days_overdue, application)
                )

        expired_deadlines.sort(key=lambda item: item[0])

        if expired_deadlines:
            st.warning(
                f"You have {len(expired_deadlines)} application deadline(s) "
                "that have passed. Review these opportunities."
            )

            for deadline_date, days_overdue, application in expired_deadlines:
                company_name = (
                    application["company"] or "Company not provided"
                )

                with st.container(border=True):
                    expired_col1, expired_col2 = st.columns([3, 1])

                    with expired_col1:
                        st.markdown(f"**{application['job_title']}**")
                        st.write(company_name)
                        st.caption(
                            f"Current status: {application['status']}"
                        )

                    with expired_col2:
                        st.metric("Days Past Deadline", days_overdue)
                        st.caption(deadline_date.strftime("%d %b %Y"))
        else:
            st.success("No expired application deadlines.")

        # UPCOMING FOLLOW-UPS
        st.divider()
        st.subheader("📅 Upcoming Follow-ups")
        upcoming_follow_ups = []

        for application in applications:
            follow_up_date = parse_follow_up_date(
                application.get("follow_up_date")
            )
            if follow_up_date and follow_up_date >= today:
                upcoming_follow_ups.append((follow_up_date, application))

        upcoming_follow_ups.sort(key=lambda item: item[0])

        if upcoming_follow_ups:
            st.caption(
                f"You have {len(upcoming_follow_ups)} upcoming "
                "follow-up(s), ordered by date."
            )
            for follow_up_date, application in upcoming_follow_ups:
                days_until = (follow_up_date - today).days
                timing_label = (
                    "Today" if days_until == 0
                    else "Tomorrow" if days_until == 1
                    else f"In {days_until} days"
                )
                company_name = (
                    application["company"] or "Company not provided"
                )
                with st.container(border=True):
                    follow_col1, follow_col2 = st.columns([3, 1])
                    with follow_col1:
                        st.markdown(f"**{application['job_title']}**")
                        st.write(company_name)
                        st.caption(f"Status: {application['status']}")
                    with follow_col2:
                        st.metric(
                            "Follow-up Date",
                            follow_up_date.strftime("%d %b %Y"),
                        )
                        st.caption(timing_label)
        else:
            st.info(
                "No upcoming follow-ups scheduled. "
                "Set a follow-up date in an application's update form."
            )

        # OVERDUE FOLLOW-UP ALERTS
        st.divider()
        st.subheader("🚨 Overdue Follow-ups")
        overdue_follow_ups = []

        for application in applications:
            follow_up_date = parse_follow_up_date(
                application.get("follow_up_date")
            )
            if follow_up_date and follow_up_date < today:
                days_overdue = (today - follow_up_date).days
                overdue_follow_ups.append(
                    (follow_up_date, days_overdue, application)
                )

        overdue_follow_ups.sort(key=lambda item: item[0])

        if overdue_follow_ups:
            st.error(
                f"You have {len(overdue_follow_ups)} overdue follow-up(s). "
                "Review these applications and update their follow-up dates."
            )
            for follow_up_date, days_overdue, application in overdue_follow_ups:
                company_name = (
                    application["company"] or "Company not provided"
                )
                with st.container(border=True):
                    overdue_col1, overdue_col2 = st.columns([3, 1])
                    with overdue_col1:
                        st.markdown(f"**{application['job_title']}**")
                        st.write(company_name)
                        st.caption(
                            f"Current status: {application['status']}"
                        )
                    with overdue_col2:
                        st.metric("Days Overdue", days_overdue)
                        st.caption(follow_up_date.strftime("%d %b %Y"))
        else:
            st.success(
                "You're all caught up! You have no overdue follow-ups."
            )

        # EXPORT APPLICATION TRACKER
        st.divider()
        st.subheader("Export Application Tracker")
        csv_buffer = io.StringIO()
        csv_writer = csv.writer(csv_buffer)
        csv_writer.writerow([
            "Job Title", "Company", "Status", "Priority", "Date Added",
            "Application Date", "Application Deadline", "Follow-up Date",
            "Job URL", "Notes", "Last Updated",
        ])

        for application in applications:
            csv_writer.writerow([
                application["job_title"],
                application["company"] or "Company not provided",
                application["status"],
                application.get("priority") or "Medium",
                application["date_added"],
                application.get("application_date") or "",
                application.get("deadline") or "",
                application.get("follow_up_date") or "",
                application.get("job_url") or "",
                application.get("notes") or "",
                application["last_updated"],
            ])

        st.download_button(
            label="📥 Download All Tracked Applications as CSV",
            data=csv_buffer.getvalue(),
            file_name="application_tracker.csv",
            mime="text/csv",
        )

        # SEARCH, FILTER AND SORT APPLICATIONS
        st.divider()
        st.subheader("Your Tracked Applications")
        st.write(
            "Search and organize your applications using the controls below."
        )

        application_search = st.text_input(
            "Search Applications",
            placeholder="Search by job title, company, or notes...",
            key="application_tracker_search",
        )

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:
            selected_status_filter = st.selectbox(
                "Filter by Status",
                ["All Statuses"] + application_statuses,
                key="application_tracker_status_filter",
            )

        with filter_col2:
            selected_priority_filter = st.selectbox(
                "Filter by Priority",
                ["All Priorities", "High", "Medium", "Low"],
                key="application_tracker_priority_filter",
            )

        with filter_col3:
            selected_deadline_filter = st.selectbox(
                "Filter by Deadline",
                [
                    "All Deadlines",
                    "No Deadline",
                    "Overdue",
                    "Due Today",
                    "Due Within 7 Days",
                    "Due Later",
                ],
                key="application_tracker_deadline_filter",
            )

        sort_col1, sort_col2 = st.columns(2)

        with sort_col1:
            selected_sort_option = st.selectbox(
                "Sort Applications By",
                ["Date Added", "Application Date", "Deadline"],
                key="application_tracker_sort_by",
            )

        with sort_col2:
            selected_sort_order = st.selectbox(
                "Sort Order",
                ["Newest First", "Oldest First"],
                key="application_tracker_sort_order",
            )

        filtered_applications = organize_applications(
            applications,
            search_term=application_search,
            status_filter=selected_status_filter,
            priority_filter=selected_priority_filter,
            deadline_filter=selected_deadline_filter,
            sort_by=selected_sort_option,
            descending=(selected_sort_order == "Newest First"),
        )

        st.caption(
            f"Showing {len(filtered_applications)} of "
            f"{total_applications} tracked application(s)."
        )

        if filtered_applications:
            for application in filtered_applications:
                job_title = application["job_title"]
                company = application["company"] or "Company not provided"
                status = application["status"]
                priority = application.get("priority") or "Medium"
                application_id = application["id"]

                with st.expander(
                    f"{job_title} at {company} — {status} — {priority} Priority"
                ):
                    st.write(f"**Current Status:** {status}")
                    st.write(f"**Current Priority:** {priority}")
                    st.write(f"**Date Added:** {application['date_added']}")

                    if application.get("application_date"):
                        st.write(
                            f"**Application Date:** "
                            f"{application['application_date']}"
                        )

                    if application.get("deadline"):
                        st.write(
                            f"**Application Deadline:** "
                            f"{application['deadline']}"
                        )

                    if application.get("follow_up_date"):
                        st.write(
                            f"**Follow-up Date:** "
                            f"{application['follow_up_date']}"
                        )

                    if application.get("job_url"):
                        st.write(f"**Job URL:** {application['job_url']}")
                    if application.get("notes"):
                        st.write(f"**Notes:** {application['notes']}")

                    st.caption(
                        f"Last updated: {application['last_updated']}"
                    )
                    st.divider()
                    st.markdown("**Update Application Details**")

                    status_index = (
                        application_statuses.index(status)
                        if status in application_statuses else 0
                    )
                    priority_options = ["High", "Medium", "Low"]
                    priority_index = (
                        priority_options.index(priority)
                        if priority in priority_options else 1
                    )

                    with st.form(f"update_application_{application_id}"):
                        updated_status = st.selectbox(
                            "Application Status",
                            application_statuses,
                            index=status_index,
                        )
                        updated_priority = st.selectbox(
                            "Application Priority",
                            priority_options,
                            index=priority_index,
                            help=(
                                "High: act on this opportunity first. "
                                "Medium: normal priority. Low: lower urgency."
                            ),
                        )
                        updated_application_date = st.text_input(
                            "Application Date (YYYY-MM-DD)",
                            value=application.get("application_date") or "",
                            placeholder="2026-12-04",
                        )
                        updated_deadline = st.text_input(
                            "Application Deadline (YYYY-MM-DD)",
                            value=application.get("deadline") or "",
                            placeholder="2026-12-15",
                            help="Leave blank to remove the application deadline.",
                        )
                        updated_follow_up_date = st.text_input(
                            "Follow-up Date (YYYY-MM-DD)",
                            value=application.get("follow_up_date") or "",
                            placeholder="2026-12-10",
                            help="Leave blank to remove the follow-up date.",
                        )
                        updated_url = st.text_input(
                            "Job Application URL",
                            value=application.get("job_url") or "",
                        )
                        updated_notes = st.text_area(
                            "Notes",
                            value=application.get("notes") or "",
                        )
                        update_submitted = st.form_submit_button(
                            "Save Application Changes"
                        )

                        if update_submitted:
                            date_value = updated_application_date.strip()
                            deadline_value = updated_deadline.strip()
                            follow_up_value = updated_follow_up_date.strip()

                            if date_value:
                                try:
                                    datetime.strptime(date_value, "%Y-%m-%d")
                                except ValueError:
                                    st.error(
                                        "Enter the application date "
                                        "in YYYY-MM-DD format."
                                    )
                                    st.stop()

                            if deadline_value:
                                try:
                                    datetime.strptime(
                                        deadline_value, "%Y-%m-%d"
                                    )
                                except ValueError:
                                    st.error(
                                        "Enter the application deadline "
                                        "in YYYY-MM-DD format."
                                    )
                                    st.stop()

                            if follow_up_value:
                                try:
                                    datetime.strptime(
                                        follow_up_value, "%Y-%m-%d"
                                    )
                                except ValueError:
                                    st.error(
                                        "Enter the follow-up date "
                                        "in YYYY-MM-DD format."
                                    )
                                    st.stop()

                            old_status = application["status"]
                            success = update_job_application(
                                application_id=application_id,
                                status=updated_status,
                                application_date=date_value or None,
                                job_url=updated_url.strip(),
                                notes=updated_notes.strip(),
                            )

                            if success:
                                priority_success = update_application_priority(
                                    application_id=application_id,
                                    priority=updated_priority,
                                )
                                follow_up_success = update_application_follow_up(
                                    application_id=application_id,
                                    follow_up_date=follow_up_value or None,
                                )
                                deadline_success = update_application_deadline(
                                    application_id=application_id,
                                    deadline=deadline_value or None,
                                )

                                if (
                                    follow_up_success
                                    and priority_success
                                    and deadline_success
                                ):
                                    if old_status != updated_status:
                                        add_application_history(
                                            application_id,
                                            "Status Update",
                                            (
                                                f"Status changed from "
                                                f"{old_status} to "
                                                f"{updated_status}."
                                            ),
                                            date.today().isoformat(),
                                        )

                                    st.success(
                                        "Application details, priority, "
                                        "deadline, and follow-up date "
                                        "updated successfully!"
                                    )
                                    st.rerun()
                                else:
                                    st.error(
                                        "Application details were updated, "
                                        "but one or more additional fields "
                                        "could not be saved."
                                    )
                            else:
                                st.error("Could not update this application.")

                    # APPLICATION HISTORY
                    st.divider()
                    st.subheader("🗂️ Application History")
                    application_history = get_application_history(
                        application_id
                    )

                    st.markdown("**Add a History Entry**")
                    with st.form(f"add_history_{application_id}"):
                        event_type = st.selectbox(
                            "Event Type",
                            history_event_types,
                            key=f"event_type_{application_id}",
                        )
                        event_description = st.text_area(
                            "What happened?",
                            placeholder=(
                                "Example: Completed the technical assessment "
                                "and received confirmation."
                            ),
                            key=f"event_description_{application_id}",
                        )
                        event_date = st.date_input(
                            "Event Date",
                            value=date.today(),
                            key=f"event_date_{application_id}",
                        )
                        history_submitted = st.form_submit_button(
                            "Add History Entry"
                        )

                        if history_submitted:
                            if not event_description.strip():
                                st.error("Please enter an event description.")
                            else:
                                history_id = add_application_history(
                                    application_id,
                                    event_type,
                                    event_description.strip(),
                                    event_date.isoformat(),
                                )
                                if history_id:
                                    st.success("History entry added!")
                                    st.rerun()
                                else:
                                    st.error(
                                        "Could not save this history entry."
                                    )

                    st.markdown("**Recorded Timeline**")

                    if application_history:
                        for entry in application_history:
                            with st.container(border=True):
                                event_col1, event_col2 = st.columns([5, 1])
                                with event_col1:
                                    st.markdown(
                                        f"**{entry['event_type']}**"
                                    )
                                    st.write(entry["description"])
                                    st.caption(
                                        f"Event date: "
                                        f"{entry.get('event_date') or 'Not specified'}"
                                    )
                                    st.caption(
                                        f"Recorded: {entry['date_recorded']}"
                                    )
                                with event_col2:
                                    if st.button(
                                        "Delete",
                                        key=f"delete_history_{entry['id']}",
                                    ):
                                        if delete_application_history(
                                            entry["id"]
                                        ):
                                            st.success("History entry deleted.")
                                            st.rerun()
                                        else:
                                            st.error(
                                                "Could not delete this entry."
                                            )
                    else:
                        st.info(
                            "No history entries yet. Add an entry above "
                            "to start recording this application's timeline."
                        )
        else:
            st.info("No applications match your search and filter settings.")
    else:
        st.info(
            "Your Application Tracker is empty. Add one of your saved "
            "jobs above to get started."
        )


# MATCH HISTORY PAGE
elif page == "Match History":
    st.title("Match History")
    st.write("Review your previously saved job match analyses.")
    st.divider()
    history = get_match_history()

    if history:
        scores = [result["match_score"] for result in history]
        total_analyses = len(history)
        average_score = sum(scores) / total_analyses
        highest_score = max(scores)
        strong_matches = sum(1 for score in scores if score >= 80)

        st.subheader("Your Matching Statistics")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Analyses", total_analyses)
        with col2:
            st.metric("Average Match Score", f"{average_score:.1f}%")
        with col3:
            st.metric("Highest Match Score", f"{highest_score:.1f}%")
        with col4:
            st.metric("Strong Matches", strong_matches)

        st.divider()
        st.subheader("Match Category Summary")
        match_categories = [
            "Strong Match", "Good Match", "Partial Match", "Low Match"
        ]
        category_counts = {
            category: sum(
                1 for result in history
                if get_match_label(result["match_score"]) == category
            )
            for category in match_categories
        }

        col1, col2, col3, col4 = st.columns(4)
        for column, category in zip(
            [col1, col2, col3, col4], match_categories
        ):
            with column:
                st.metric(category, category_counts[category])

        chart_data = pd.DataFrame({
            "Match Category": match_categories,
            "Number of Analyses": [
                category_counts[category] for category in match_categories
            ],
        })
        st.bar_chart(
            chart_data,
            x="Match Category",
            y="Number of Analyses",
        )
        st.caption(
            "This chart shows the distribution of all your saved "
            "match analyses by category."
        )

        st.divider()
        st.subheader("Match Score Distribution")
        score_ranges = [
            "0–19%", "20–39%", "40–59%", "60–79%", "80–100%"
        ]
        score_distribution = {
            "0–19%": sum(1 for score in scores if 0 <= score < 20),
            "20–39%": sum(1 for score in scores if 20 <= score < 40),
            "40–59%": sum(1 for score in scores if 40 <= score < 60),
            "60–79%": sum(1 for score in scores if 60 <= score < 80),
            "80–100%": sum(1 for score in scores if 80 <= score <= 100),
        }
        distribution_data = pd.DataFrame({
            "Score Range": score_ranges,
            "Number of Analyses": [
                score_distribution[item] for item in score_ranges
            ],
        })
        st.bar_chart(
            distribution_data,
            x="Score Range",
            y="Number of Analyses",
        )

        st.divider()
        st.subheader("Match Score Insights")
        job_readiness_matches = sum(1 for score in scores if score >= 60)
        low_matches = sum(1 for score in scores if score < 40)
        success_rate = job_readiness_matches / total_analyses * 100
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Job Readiness Matches", job_readiness_matches)
        with col2:
            st.metric("Low Matches", low_matches)
        with col3:
            st.metric("Success Rate", f"{success_rate:.1f}%")

        st.caption(
            "These insights are calculated using all your saved "
            "analyses, regardless of the filters below."
        )
        st.divider()
        st.subheader("Saved Analyses")

        search_query = st.text_input(
            "Search by Job Title or Company",
            placeholder="Enter a job title or company name...",
        ).strip().lower()

        searched_history = [
            result for result in history
            if (
                search_query in (result["job_title"] or "").lower()
                or search_query in (result["company"] or "").lower()
            )
        ]

        selected_category = st.selectbox(
            "Filter by Match Category",
            ["All Matches"] + match_categories,
        )
        filtered_history = [
            result for result in searched_history
            if (
                selected_category == "All Matches"
                or get_match_label(result["match_score"]) == selected_category
            )
        ]

        date_filter = st.selectbox(
            "Filter by Analysis Date",
            ["All Dates", "Last 7 Days", "Last 30 Days", "Last 90 Days"],
        )
        today = datetime.now().date()
        date_ranges = {
            "Last 7 Days": today - timedelta(days=7),
            "Last 30 Days": today - timedelta(days=30),
            "Last 90 Days": today - timedelta(days=90),
        }

        if date_filter != "All Dates":
            cutoff_date = date_ranges[date_filter]
            filtered_history = [
                result for result in filtered_history
                if (
                    parse_analysis_date(result["analysis_date"]) is not None
                    and parse_analysis_date(result["analysis_date"]) >= cutoff_date
                    and parse_analysis_date(result["analysis_date"]) <= today
                )
            ]

        minimum_score = st.slider(
            "Minimum Match Score",
            min_value=0,
            max_value=100,
            value=0,
            step=5,
            format="%d%%",
        )
        filtered_history = [
            result for result in filtered_history
            if result["match_score"] >= minimum_score
        ]
        st.caption(
            f"Showing analyses with a match score of at least "
            f"{minimum_score}%."
        )

        sort_option = st.selectbox(
            "Sort Analyses By",
            [
                "Newest First",
                "Oldest First",
                "Highest Match Score",
                "Lowest Match Score",
            ],
        )

        if sort_option == "Newest First":
            sorted_history = sorted(
                filtered_history,
                key=lambda result: result["analysis_date"] or "",
                reverse=True,
            )
        elif sort_option == "Oldest First":
            sorted_history = sorted(
                filtered_history,
                key=lambda result: result["analysis_date"] or "",
            )
        elif sort_option == "Highest Match Score":
            sorted_history = sorted(
                filtered_history,
                key=lambda result: result["match_score"],
                reverse=True,
            )
        else:
            sorted_history = sorted(
                filtered_history,
                key=lambda result: result["match_score"],
            )

        if sorted_history:
            csv_buffer = io.StringIO()
            csv_writer = csv.writer(csv_buffer)
            csv_writer.writerow([
                "Job Title", "Company", "Analysis Date", "Match Score",
                "Match Category", "Matched Skills", "Missing Skills",
            ])
            for result in sorted_history:
                csv_writer.writerow([
                    result["job_title"],
                    result["company"] or "Company not provided",
                    result["analysis_date"],
                    result["match_score"],
                    get_match_label(result["match_score"]),
                    ", ".join(result["matched_skills"] or []),
                    ", ".join(result["missing_skills"] or []),
                ])
            st.download_button(
                label="📥 Download Visible Results as CSV",
                data=csv_buffer.getvalue(),
                file_name="job_match_history.csv",
                mime="text/csv",
            )

            for result in sorted_history:
                job_title = result["job_title"]
                company = result["company"] or "Company not provided"
                score = result["match_score"]
                match_label = get_match_label(score)

                with st.expander(
                    f"{job_title} at {company} — {score:.1f}% Match"
                ):
                    st.write(f"**Analysis date:** {result['analysis_date']}")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Match Score", f"{score:.1f}%")
                    with col2:
                        st.metric("Match Category", match_label)
                    st.progress(min(max(score / 100, 0.0), 1.0))
                    st.divider()
                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("**Matched Skills**")
                        if result["matched_skills"]:
                            for skill in result["matched_skills"]:
                                st.success(skill)
                        else:
                            st.info("No matching skills found.")

                    with col2:
                        st.markdown("**Missing Skills**")
                        if result["missing_skills"]:
                            for skill in result["missing_skills"]:
                                st.warning(skill)
                        else:
                            st.success("No missing skills!")
        else:
            st.info(
                "No saved analyses match your search and filter settings."
            )

        st.divider()
        st.subheader("Manage Match History")
        st.warning(
            "Clearing match history permanently deletes all saved match "
            "analyses. Your skills, saved jobs, and job requirements "
            "will not be deleted."
        )

        if "confirm_clear_history" not in st.session_state:
            st.session_state["confirm_clear_history"] = False

        if not st.session_state["confirm_clear_history"]:
            if st.button("🗑️ Clear Match History", type="secondary"):
                st.session_state["confirm_clear_history"] = True
                st.rerun()
        else:
            st.error("Are you sure? This action cannot be undone.")
            confirm_col, cancel_col = st.columns(2)

            with confirm_col:
                if st.button(
                    "Yes, Delete All Match History",
                    type="primary",
                ):
                    try:
                        deleted_count = delete_all_match_history()
                        st.session_state["confirm_clear_history"] = False
                        st.session_state.pop("comparison_result", None)
                        st.success(
                            f"Successfully deleted {deleted_count} "
                            f"match history record(s)."
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not clear match history: {error}")

            with cancel_col:
                if st.button("Cancel"):
                    st.session_state["confirm_clear_history"] = False
                    st.rerun()
    else:
        st.info(
            "You haven't saved any match analyses yet. "
            "Analyze a job to start building your history."
        )
