import streamlit as st
from src.database import create_tables

st.set_page_config(
    page_title="Explainable Job Match Analyzer",
    page_icon="🎯",
    layout="wide",
)
create_tables()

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

elif page == "My Skills":
    st.title("My Skills")
    st.info("Your skills management page is coming next.")

elif page == "Analyze a Job":
    st.title("Analyze a Job")
    st.info("Your job analysis page is coming next.")

elif page == "Match History":
    st.title("Match History")
    st.info("Your previous job analyses will appear here.")