import streamlit as st
import plotly.graph_objects as go

# Mock skill requirements for different roles
career_roles = {
    "Data Scientist": ["Python", "Statistics", "Machine Learning", "SQL", "Deep Learning"],
    "Full Stack Developer": ["HTML", "CSS", "JavaScript", "React", "Node.js", "Databases"],
    "Product Manager": ["Market Research", "Communication", "Agile", "Roadmapping", "Analytics"]
}

# Streamlit UI
st.set_page_config(page_title="AI Career Strategist Prototype", layout="wide")

st.title("🚀 AI Career Strategist Prototype")
st.write("Upload your resume or paste text, choose a career goal, and see your personalized roadmap!")

resume_text = st.text_area("📄 Paste Resume Text Here", height=200)

career_goal = st.selectbox("🎯 Select Your Target Career Role", list(career_roles.keys()))

if st.button("Generate Career Roadmap"):
    if resume_text.strip() == "":
        st.warning("Please paste some resume text!")
    else:
        # Mock skill extraction from resume (keyword matching)
        resume_skills = []
        for skill in career_roles[career_goal]:
            if skill.lower() in resume_text.lower():
                resume_skills.append(skill)

        missing_skills = [s for s in career_roles[career_goal] if s not in resume_skills]

        st.subheader("✅ Extracted Skills from Resume")
        st.write(", ".join(resume_skills) if resume_skills else "No relevant skills found")

        st.subheader("⚠️ Missing Skills for " + career_goal)
        st.write(", ".join(missing_skills) if missing_skills else "You have all required skills!")

        # Mock Roadmap
        roadmap = [
            "Step 1: Learn " + (missing_skills[0] if missing_skills else "Advanced Skills"),
            "Step 2: Build Projects showcasing your expertise",
            "Step 3: Get Internship / Freelance Experience",
            "Step 4: Apply for " + career_goal + " roles"
        ]

        st.subheader("📌 Suggested Career Roadmap")
        for step in roadmap:
            st.write("🔹 " + step)

        # ---- Interactive Sankey Roadmap ----
        labels = ["Current Skills"] + resume_skills + missing_skills + [career_goal]
        sources, targets, values = [], [], []

        # Connect resume skills → target role
        for skill in resume_skills:
            sources.append(labels.index(skill))
            targets.append(labels.index(career_goal))
            values.append(1)

        # Connect missing skills → target role
        for skill in missing_skills:
            sources.append(labels.index(skill))
            targets.append(labels.index(career_goal))
            values.append(1)

        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=20,
                thickness=20,
                line=dict(color="black", width=0.5),
                label=labels
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values
            )
        )])

        st.subheader("🌐 Interactive Career Roadmap")
        st.plotly_chart(fig, use_container_width=True)
