
import streamlit as st
import os
from groq import Groq
from datetime import datetime


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Learning Roadmap Generator",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.main {
    background-color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}

.hero {
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    padding: 35px;
    border-radius: 18px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #e0e7ff;
    font-size: 17px;
}

div.stButton > button {
    background: linear-gradient(90deg, #2563eb, #7c3aed);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover {
    background: #1d4ed8;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. GROQ API CONFIGURATION
# ==========================================

def get_groq_client():

    # First, check Streamlit Secrets
    api_key = None

    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        pass

    # Also support environment variables
    if not api_key:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key not found. "
            "Please configure GROQ_API_KEY in your secrets."
        )

    return Groq(api_key=api_key)


# ==========================================
# 4. ROADMAP GENERATION FUNCTION
# ==========================================

def generate_roadmap(
    skill,
    level,
    duration,
    daily_hours
):

    # Validate inputs
    if not skill or not skill.strip():
        raise ValueError(
            "Please enter the skill you want to learn."
        )

    # Duration mapping
    duration_days = {
        "2 Weeks": 14,
        "1 Month": 30,
        "3 Months": 90,
        "6 Months": 180
    }

    total_days = duration_days[duration]

    total_hours = total_days * daily_hours

    # Create Groq client
    client = get_groq_client()

    # ======================================
    # 5. AI PROMPT
    # ======================================

    prompt = f"""
You are an expert educational mentor,
curriculum designer and learning roadmap specialist.

Your task is to create a personalized,
practical and realistic learning roadmap.

USER INFORMATION:

Skill: {skill}
Current Knowledge Level: {level}
Learning Duration: {duration}
Daily Study Hours: {daily_hours}
Total Available Study Hours: {total_hours}
Total Learning Days: {total_days}

ROADMAP INSTRUCTIONS:

1. Analyze the user's current knowledge level.

2. Start from the appropriate level.
Do not waste an advanced learner's time
by teaching basic concepts unnecessarily.

3. Divide the learning journey into logical phases.

4. Include important topics in every phase.

5. Allocate realistic time to every phase.

6. Recommend practical exercises and assignments.

7. Include mini-projects to strengthen understanding.

8. Suggest a final practical project.

9. Recommend free learning resources, including:
   - Official documentation
   - YouTube tutorials
   - Free online courses
   - Practice platforms

10. Include revision and practice sessions.

11. Explain the expected learning outcomes.

12. Make the roadmap achievable within the
available study time.

TIME MANAGEMENT:

- Total available study time is {total_hours} hours.
- Do not exceed the available study hours.
- Keep the roadmap within {total_days} days.
- Include time for practice and projects.
- Do not overload the learner.

OUTPUT FORMAT:

# Personalized Learning Roadmap

## 1. Learning Overview
Explain the learning goal and expected outcome.

## 2. Learning Strategy
Explain how the learner should approach the skill.

## 3. Step-by-Step Learning Phases

For every phase include:

- Phase title
- Estimated duration
- Topics to cover
- Practical exercises
- Mini-project
- Free learning resources

## 4. Weekly Study Plan

Create a weekly learning schedule.

## 5. Practical Projects

Suggest projects appropriate to the learner's level.

## 6. Final Project

Suggest one comprehensive project.

## 7. Free Learning Resources

Recommend useful free resources with direct URLs
only when you are confident they are correct.
Never invent website URLs.

## 8. Expected Learning Outcomes

Explain what the learner should be able to do
after completing the roadmap.

## 9. Tips for Success

Give practical advice to remain consistent.

FORMATTING:

- Use clear headings.
- Use bullet points.
- Use tables where helpful.
- Use beginner-friendly English.
- Avoid unnecessary theoretical details.
- Make the roadmap specific to the requested skill.
- Clearly distinguish study hours from calendar days.
"""

    # ======================================
    # 6. CALL GROQ API
    # ======================================

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert learning mentor. "
                    "Generate practical, realistic and "
                    "well-structured learning roadmaps."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.4,

        max_tokens=5000

    )

    # Extract AI response
    roadmap = response.choices[0].message.content

    if not roadmap:
        raise ValueError("The AI returned an empty response.")

    return roadmap, total_hours


# ==========================================
# 7. APPLICATION HEADER
# ==========================================

st.markdown("""
<div class="hero">

    <h1>AI Learning Roadmap Generator</h1>

    <p>
        Turn your learning goals into a personalized,
        step-by-step learning journey.
    </p>

</div>
""", unsafe_allow_html=True)


# ==========================================
# 8. INTRODUCTION
# ==========================================

st.markdown("## Build Your Learning Journey")

st.write(
    "Tell us what you want to learn, your current "
    "knowledge level and how much time you can dedicate. "
    "Our AI mentor will create a personalized roadmap for you."
)

st.divider()


# ==========================================
# 9. USER INPUT SECTION
# ==========================================

col1, col2 = st.columns(2)

with col1:

    skill = st.text_input(
        "What skill do you want to learn?",
        placeholder="e.g. Python, Machine Learning, Web Development"
    )

    level = st.selectbox(
        "What is your current knowledge level?",
        [
            "Beginner",
            "Intermediate",
            "Have Good Knowledge"
        ]
    )


with col2:

    duration = st.selectbox(
        "How much time do you have?",
        [
            "2 Weeks",
            "1 Month",
            "3 Months",
            "6 Months"
        ],
        index=2
    )

    daily_hours = st.selectbox(
        "How many hours can you study daily?",
        [1, 2, 3, 5],
        index=1
    )


# ==========================================
# 10. STUDY TIME SUMMARY
# ==========================================

duration_days = {
    "2 Weeks": 14,
    "1 Month": 30,
    "3 Months": 90,
    "6 Months": 180
}

total_hours = duration_days[duration] * daily_hours

st.divider()

st.markdown("### Your Learning Commitment")

metric1, metric2, metric3 = st.columns(3)

metric1.metric(
    "Learning Duration",
    duration
)

metric2.metric(
    "Daily Study Time",
    f"{daily_hours} Hours"
)

metric3.metric(
    "Total Study Hours",
    f"{total_hours} Hours"
)


# ==========================================
# 11. GENERATE ROADMAP BUTTON
# ==========================================

st.divider()

if st.button(
    "Generate My Roadmap",
    use_container_width=True
):

    if not skill.strip():

        st.warning(
            "Please enter the skill you want to learn."
        )

    else:

        try:

            with st.spinner(
                "Your AI mentor is preparing your roadmap..."
            ):

                roadmap, available_hours = generate_roadmap(
                    skill,
                    level,
                    duration,
                    daily_hours
                )

            # Save roadmap in session state
            st.session_state["roadmap"] = roadmap
            st.session_state["skill"] = skill

            st.success(
                "Your personalized learning roadmap is ready!"
            )

        except ValueError as e:

            st.error(str(e))

        except Exception as e:

            st.error(
                "Something went wrong while generating "
                "your roadmap. Please try again."
            )

            st.caption(f"Technical details: {str(e)}")


# ==========================================
# 12. DISPLAY GENERATED ROADMAP
# ==========================================

if "roadmap" in st.session_state:

    st.divider()

    st.markdown("## Your Personalized Roadmap")

    st.markdown(
        f"### Learning Skill: {st.session_state['skill']}"
    )

    st.markdown(
        st.session_state["roadmap"]
    )

    st.divider()

    # Download roadmap
    st.download_button(
        label="Download My Roadmap",
        data=st.session_state["roadmap"],
        file_name="my_learning_roadmap.md",
        mime="text/markdown",
        use_container_width=True
    )


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:gray;">

        <p>
            AI-Powered Learning Roadmap Generator
        </p>

        <p>
            Built with Python, Streamlit and Groq AI
        </p>

    </div>
    """,
    unsafe_allow_html=True
)
