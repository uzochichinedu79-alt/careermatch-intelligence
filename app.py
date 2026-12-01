
import streamlit as st

from src.database import (
    create_tables,
    get_user_skills,
    add_skill,
    update_skill,
    delete_skill,
)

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

                # EDIT SKILL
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
                                st.success(
                                    "Skill updated successfully!"
                                )
                                st.rerun()
                            else:
                                st.error(
                                    "Could not update skill. "
                                    "Check whether the name already exists."
                                )

                # DELETE SKILL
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
    st.info("Your job analysis page is coming next.")

# MATCH HISTORY PAGE
elif page == "Match History":
    st.title("Match History")
    st.info("Your previous job analyses will appear here.")
