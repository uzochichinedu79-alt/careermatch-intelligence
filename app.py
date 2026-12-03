
import streamlit as st
import csv
import io
import pandas as pd

from src.database import (
    create_tables,
    get_user_skills,
    add_skill,
    update_skill,
    delete_skill,
    add_job,
    get_all_jobs,
    save_job_requirements,
    get_job_requirements,
    save_match_result,
    get_match_history,
)

from src.skills_extractor import extract_all_skills
from src.recommendations import generate_full_report, get_match_label

st.set_page_config(
    page_title="Explainable Job Match Analyzer",
    page_icon="🎯",
    layout="wide",
)

create_tables()

# SIDEBAR NAVIGATION
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Home",
        "My Skills",
        "Analyze a Job",
        "Match History",
    ],
)

# HOME PAGE
if page == "Home":
    st.title("🎯 Explainable Job Match Analyzer")

    st.subheader("Find out how well your skills match a job.")

    st.write(
        """
        Analyze job descriptions, identify your matching skills,
        discover skill gaps, and get recommendations to improve
        your employability.
        """
    )

    st.divider()
    st.header("How it works")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("1. Your Skills")
        st.write("Build and manage your personal skills profile.")

    with col2:
        st.subheader("2. Job Analysis")
        st.write("Paste a job description to identify required skills.")

    with col3:
        st.subheader("3. Match Results")
        st.write("View your match score, skill gaps, and recommendations.")

    st.divider()
    st.info("Get started by building your personal skills profile.")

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
                success = add_skill(
                    skill_name.strip(),
                    proficiency,
                )

                if success:
                    st.success(f"{skill_name} added successfully!")
                    st.rerun()
                else:
                    st.warning(
                        "This skill already exists in your profile."
                    )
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
                        "Beginner",
                        "Intermediate",
                        "Advanced",
                        "Expert",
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

                    update_submitted = st.form_submit_button(
                        "Save Changes"
                    )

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
                    success = delete_skill(skill["id"])

                    if success:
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

        submitted = st.form_submit_button(
            "Save and Extract Skills"
        )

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

    # DISPLAY SAVED JOBS
    st.divider()
    st.subheader("Your Saved Jobs")

    saved_jobs = get_all_jobs()

    if saved_jobs:

        job_options = {
            (
                f"{job['job_title']} - "
                f"{job['company'] or 'Company not provided'} "
                f"(ID: {job['id']})"
            ): job["id"]
            for job in saved_jobs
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
                item["skill_name"]
                for item in job_requirements
            ]

            st.write(", ".join(required_skills))

            st.metric(
                "Total Required Skills",
                len(required_skills),
            )
        else:
            required_skills = []
            st.warning("No extracted requirements found for this job.")

        st.divider()

        # RETRIEVE PERSONAL SKILLS
        st.subheader("Your Personal Skills Profile")

        user_skills = get_user_skills()

        if user_skills:
            user_skill_names = [
                skill["skill_name"]
                for skill in user_skills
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

        # GENERATE AND SAVE MATCH REPORT
        st.divider()
        st.subheader("Skills Comparison")

        if st.button("Analyze My Job Match", type="primary"):

            if not user_skill_names:
                st.warning("Add skills to your profile before matching.")

            elif not required_skills:
                st.warning("This job has no saved requirements to compare.")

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
                st.metric(
                    "Match Score",
                    f"{report['match_score']}%",
                )

            with col2:
                st.metric(
                    "Match Category",
                    report["match_label"],
                )

            st.progress(
                min(report["match_score"] / 100, 1.0)
            )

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

# MATCH HISTORY PAGE
elif page == "Match History":
    st.title("Match History")

    st.write("Review your previously saved job match analyses.")

    st.divider()

    history = get_match_history()

    if history:
        # CALCULATE HISTORY STATISTICS
        scores = [
            result["match_score"]
            for result in history
        ]

        total_analyses = len(history)
        average_score = sum(scores) / total_analyses
        highest_score = max(scores)
        strong_matches = sum(
            1 for score in scores if score >= 80
        )

        st.subheader("Your Matching Statistics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Analyses",
                total_analyses,
            )

        with col2:
            st.metric(
                "Average Match Score",
                f"{average_score:.1f}%",
            )

        with col3:
            st.metric(
                "Highest Match Score",
                f"{highest_score:.1f}%",
            )

        with col4:
            st.metric(
                "Strong Matches",
                strong_matches,
            )

        # MATCH CATEGORY SUMMARY DASHBOARD
        st.divider()
        st.subheader("Match Category Summary")

        match_categories = [
            "Strong Match",
            "Good Match",
            "Partial Match",
            "Low Match",
        ]

        category_counts = {
            category: sum(
                1
                for result in history
                if get_match_label(result["match_score"]) == category
            )
            for category in match_categories
        }

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Strong Matches",
                category_counts["Strong Match"],
            )

        with col2:
            st.metric(
                "Good Matches",
                category_counts["Good Match"],
            )

        with col3:
            st.metric(
                "Partial Matches",
                category_counts["Partial Match"],
            )

        with col4:
            st.metric(
                "Low Matches",
                category_counts["Low Match"],
            )

        chart_data = pd.DataFrame({
            "Match Category": match_categories,
            "Number of Analyses": [
                category_counts[category]
                for category in match_categories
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
        st.subheader("Saved Analyses")

        # SEARCH MATCH HISTORY
        search_query = st.text_input(
            "Search by Job Title or Company",
            placeholder="Enter a job title or company name...",
        ).strip().lower()

        searched_history = [
            result
            for result in history
            if (
                search_query in (result["job_title"] or "").lower()
                or search_query in (result["company"] or "").lower()
            )
        ]

        # FILTER MATCH HISTORY BY CATEGORY
        selected_category = st.selectbox(
            "Filter by Match Category",
            ["All Matches"] + match_categories,
        )

        filtered_history = [
            result
            for result in searched_history
            if (
                selected_category == "All Matches"
                or get_match_label(result["match_score"]) == selected_category
            )
        ]

        # SORT MATCH HISTORY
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

        # EXPORT MATCH HISTORY TO CSV
        if sorted_history:
            csv_buffer = io.StringIO()

            csv_writer = csv.writer(csv_buffer)

            csv_writer.writerow([
                "Job Title",
                "Company",
                "Analysis Date",
                "Match Score",
                "Match Category",
                "Matched Skills",
                "Missing Skills",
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

        # DISPLAY MATCH HISTORY
        if sorted_history:
            for result in sorted_history:
                job_title = result["job_title"]
                company = result["company"] or "Company not provided"
                score = result["match_score"]
                match_label = get_match_label(score)

                with st.expander(
                    f"{job_title} at {company} — {score:.1f}% Match"
                ):
                    st.write(
                        f"**Analysis date:** {result['analysis_date']}"
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            "Match Score",
                            f"{score:.1f}%",
                        )

                    with col2:
                        st.metric(
                            "Match Category",
                            match_label,
                        )

                    st.progress(
                        min(max(score / 100, 0.0), 1.0)
                    )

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

    else:
        st.info(
            "You haven't saved any match analyses yet. "
            "Analyze a job to start building your history."
        )
