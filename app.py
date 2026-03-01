import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Placement Skill Alignment System", layout="wide")

st.title("🎓 Placement Skill Alignment Dashboard")
st.markdown("Student & College Skill Analytics System")

# =============================
# Sidebar
# =============================

st.sidebar.header("Configuration")
branch = st.sidebar.selectbox("Select Branch", ["CSE", "EEE", "ECE", "MECH"])
mode = st.sidebar.radio("Select Mode", ["Individual Mode", "College Mode"])

# =============================
# Load Data
# =============================

if branch == "CSE":
    companies = pd.read_csv("CSE_companies.csv")
elif branch == "EEE":
    companies = pd.read_csv("EEE_companies.csv")
elif branch == "ECE":
    companies = pd.read_csv("ECE_companies.csv")
elif branch == "MECH":
    companies = pd.read_csv("MECH_companies.csv")

skills = companies.columns[1:]

# =============================
# INDIVIDUAL MODE
# =============================

if mode == "Individual Mode":

    st.header("👤 Individual Skill Analysis")

    student_skills = {}
    cols = st.columns(3)

    for i, skill in enumerate(skills):
        student_skills[skill] = cols[i % 3].slider(skill, 1, 5, 3)

    if st.button("Analyze Alignment"):
        st.session_state.run_analysis = True

    if "run_analysis" in st.session_state and st.session_state.run_analysis:

        student_vector = np.array(list(student_skills.values()))
        results = {}

        for _, row in companies.iterrows():
            company_name = row["Company"]
            company_vector = np.array(row[1:])

            score = np.dot(student_vector, company_vector)
            max_score = np.dot(np.ones(len(student_vector)) * 5, company_vector)

            alignment = (score / max_score) * 100 if max_score != 0 else 0
            results[company_name] = round(alignment, 2)

        sorted_results = dict(sorted(results.items(), key=lambda x: x[1], reverse=True))

        result_df = pd.DataFrame(list(sorted_results.items()), columns=["Company", "Alignment %"])

        st.subheader("📊 Alignment Results")
        st.dataframe(result_df, use_container_width=True)

        # Download Alignment
        csv_alignment = result_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download Individual Alignment Report",
            data=csv_alignment,
            file_name="individual_alignment_report.csv",
            mime="text/csv"
        )

        selected_company = st.selectbox("Select Company for Detailed Analysis", companies["Company"])
        selected_row = companies[companies["Company"] == selected_company].iloc[0]

        st.subheader("📌 Detailed Skill Comparison")

        detailed_rows = []

        for skill in skills:
            required = selected_row[skill]
            student_val = student_skills[skill]
            gap = required - student_val

            if gap > 0:
                status = f"Need +{gap}"
            elif gap == 0:
                status = "Perfect Match"
            else:
                status = "Exceeds Requirement"

            detailed_rows.append([skill, required, student_val, status])
            st.write(f"{skill} → Required: {required}, Your Level: {student_val}, Status: {status}")

        detailed_df = pd.DataFrame(detailed_rows, columns=["Skill", "Required", "Your Level", "Status"])

        # Impact Analysis
        st.subheader("📈 Skill Improvement Impact")

        current_alignment = sorted_results[selected_company]
        impact_results = {}

        for skill in skills:
            if student_skills[skill] < 5:
                temp = student_skills.copy()
                temp[skill] += 1

                temp_vector = np.array(list(temp.values()))
                company_vector = np.array(selected_row[1:])

                new_score = np.dot(temp_vector, company_vector)
                max_score = np.dot(np.ones(len(temp_vector)) * 5, company_vector)

                new_alignment = (new_score / max_score) * 100 if max_score != 0 else 0
                impact_results[skill] = round(new_alignment - current_alignment, 2)

        impact_df = pd.DataFrame(
            sorted(impact_results.items(), key=lambda x: x[1], reverse=True),
            columns=["Skill", "Alignment Increase (%)"]
        )

        st.dataframe(impact_df, use_container_width=True)

# =============================
# COLLEGE MODE
# =============================

elif mode == "College Mode":

    st.header("🏫 College Analytics Dashboard")

    num_students = st.number_input("Number of Students", min_value=1, step=1)
    students_data = []

    for i in range(num_students):

        st.subheader(f"Student {i+1}")

        name = st.text_input(f"Name {i}", key=f"name{i}")
        roll = st.text_input(f"Roll {i}", key=f"roll{i}")

        student_skills = {}
        cols = st.columns(3)

        for j, skill in enumerate(skills):
            student_skills[skill] = cols[j % 3].slider(
                f"{skill} - Student {i+1}",
                1,
                5,
                3,
                key=f"{skill}{i}"
            )

        students_data.append({
            "name": name,
            "roll": roll,
            "skills": student_skills
        })

    selected_company = st.selectbox("Select Company", companies["Company"])

    tab1, tab2 = st.tabs(["📈 Ranking", "📊 Batch Analytics"])

    # =============================
    # Ranking Tab
    # =============================
    with tab1:

        if st.button("Generate Ranking"):

            selected_row = companies[companies["Company"] == selected_company].iloc[0]
            ranking = []

            for student in students_data:
                student_vector = np.array(list(student["skills"].values()))
                company_vector = np.array(selected_row[1:])

                score = np.dot(student_vector, company_vector)
                max_score = np.dot(np.ones(len(student_vector)) * 5, company_vector)

                alignment = (score / max_score) * 100 if max_score != 0 else 0
                ranking.append((student["name"], student["roll"], round(alignment, 2)))

            ranking.sort(key=lambda x: x[2], reverse=True)
            ranking_df = pd.DataFrame(ranking, columns=["Name", "Roll", "Alignment %"])

            st.dataframe(ranking_df, use_container_width=True)

            # Download Ranking
            csv_rank = ranking_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download College Ranking Report",
                data=csv_rank,
                file_name="college_ranking_report.csv",
                mime="text/csv"
            )

    # =============================
    # Batch Analytics Tab
    # =============================
    with tab2:

        if len(students_data) > 0:

            skill_matrix = np.array([list(s["skills"].values()) for s in students_data])
            avg_skills = np.mean(skill_matrix, axis=0)

            avg_df = pd.DataFrame({
                "Skill": skills,
                "Average Level": avg_skills.round(2)
            })

            st.subheader("Average Skill Level Across Batch")
            st.dataframe(avg_df, use_container_width=True)

            strongest = skills[np.argmax(avg_skills)]
            weakest = skills[np.argmin(avg_skills)]

            st.write("🔥 Strongest Skill:", strongest)
            st.write("⚠ Weakest Skill:", weakest)

            selected_row = companies[companies["Company"] == selected_company].iloc[0]
            alignments = []

            for student in students_data:
                student_vector = np.array(list(student["skills"].values()))
                company_vector = np.array(selected_row[1:])

                score = np.dot(student_vector, company_vector)
                max_score = np.dot(np.ones(len(student_vector)) * 5, company_vector)
                alignment = (score / max_score) * 100 if max_score != 0 else 0
                alignments.append(alignment)

            ready = sum(a >= 70 for a in alignments)
            moderate = sum(50 <= a < 70 for a in alignments)
            not_ready = sum(a < 50 for a in alignments)

            avg_alignment = round(np.mean(alignments), 2)

            st.subheader("Company Readiness Insight")
            st.write(f"Batch Average Alignment: {avg_alignment}%")
            st.write(f"Students ≥70%: {ready}")
            st.write(f"Students 50–69%: {moderate}")
            st.write(f"Students <50%: {not_ready}")

            # Download Batch Analytics
            batch_report = avg_df.copy()
            batch_report["Batch Average Alignment"] = avg_alignment

            csv_batch = batch_report.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download Batch Analytics Report",
                data=csv_batch,
                file_name="batch_analytics_report.csv",
                mime="text/csv"
            )