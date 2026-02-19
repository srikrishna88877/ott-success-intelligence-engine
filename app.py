import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
import base64
import os

# ---------------------------------------------------
# Page Config
# ---------------------------------------------------
st.set_page_config(page_title="OTT Success Intelligence Engine", layout="wide")

# ---------------------------------------------------
# Load Model
# ---------------------------------------------------
model = joblib.load("final_model.pkl")
feature_columns = joblib.load("feature_columns.pkl")

# ---------------------------------------------------
# Genre → Theme Mapping
# ---------------------------------------------------
genre_theme_map = {
    "Horror": ("horror.png", "#E50914"),
    "Romantic": ("romance.png", "#FF69B4"),
    "Action": ("action.png", "#FF4500"),
    "Thriller": ("thriller.png", "#1E90FF"),
    "Comedy": ("comedy.png", "#00CED1"),
    "Drama": ("drama.png", "#DAA520"),
    "Sci-Fi": ("scifi.png", "#8A2BE2"),
    "Fantasy": ("fantasy.png", "#7CFC00"),
}

# ---------------------------------------------------
# SIDEBAR – INPUT SECTION
# ---------------------------------------------------
st.sidebar.header("🎬 Content Configuration")

# 1️⃣ Genre First
genres = [col.replace("genre_", "") for col in feature_columns if col.startswith("genre_")]
selected_genre = st.sidebar.selectbox("Primary Genre", genres)

# 2️⃣ Content Type
content_type = st.sidebar.radio("Content Type", ["Movie", "TV Show"])

# 3️⃣ Platform (UI only)
platform = st.sidebar.selectbox(
    "Platform",
    ["Netflix", "Amazon Prime", "Disney+ Hotstar", "Apple TV+", "Other"]
)

# 4️⃣ Duration Logic
if content_type == "Movie":
    duration_num = st.sidebar.slider("Total Runtime (minutes)", 30, 180, 100)
else:
    seasons = st.sidebar.slider("Number of Seasons", 1, 10, 1)
    avg_episode_runtime = st.sidebar.slider("Average Episode Runtime (minutes)", 20, 90, 45)
    duration_num = seasons * avg_episode_runtime

# 5️⃣ Cast Size
cast_size = st.sidebar.slider("Cast Size", 1, 50, 10)

# 6️⃣ Lead Cast Market Strength (Likert)
lead_strength_option = st.sidebar.selectbox(
    "Lead Cast Market Strength",
    ["Emerging Talent", "Recognized Actor", "Established Star", "Superstar"]
)

lead_strength_map = {
    "Emerging Talent": 0.2,
    "Recognized Actor": 0.8,
    "Established Star": 1.4,
    "Superstar": 2.0
}

avg_star_power = lead_strength_map[lead_strength_option]

# 7️⃣ Top Actor Impact Index (Likert)
top_actor_option = st.sidebar.selectbox(
    "Top Actor Impact Profile",
    ["Supporting Cast Dominant", "Strong Lead Presence", "Multi-Star Cast", "Mega Star Anchor"]
)

top_actor_map = {
    "Supporting Cast Dominant": 0.3,
    "Strong Lead Presence": 1.0,
    "Multi-Star Cast": 1.7,
    "Mega Star Anchor": 2.3
}

max_star_power = top_actor_map[top_actor_option]

# 8️⃣ Optional Description (UI only)
description_input = st.sidebar.text_area("Movie Concept / Logline (Optional)", height=80)

# ---------------------------------------------------
# Background Logic
# ---------------------------------------------------
image_file = "drama.png"
accent_color = "#DAA520"

for key in genre_theme_map:
    if key.lower() in selected_genre.lower():
        image_file, accent_color = genre_theme_map[key]
        break

image_path = os.path.join("assets", image_file)

def get_base64_image(path):
    with open(path, "rb") as img:
        return base64.b64encode(img.read()).decode()

encoded_img = get_base64_image(image_path)

st.markdown(
    f"""
    <style>
    .stApp {{
        background:
        linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
        url("data:image/png;base64,{encoded_img}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    .main-title {{
        font-size: 50px;
        font-weight: 800;
        color: white;
        text-align: center;
        text-shadow: 0 0 25px {accent_color};
        margin-bottom: 10px;
    }}

    .subtitle {{
        font-size: 20px;
        text-align: center;
        color: #dddddd;
        margin-bottom: 20px;
    }}

    .team {{
        text-align: center;
        color: #cccccc;
        font-size: 15px;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------
# HERO SECTION
# ---------------------------------------------------
st.markdown('<div class="main-title">🎬 OTT Success Intelligence Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Creative Capital & Genre-Driven Prediction for the Indian Market</div>', unsafe_allow_html=True)
st.markdown('<div class="team"><b>Presented by:</b><br>Malaika Kapoor | Harshit Rayzada | Kanchan Bhalla | Shivanshu Mittal | Sri Krishna Aakeelu | Param Mahalingam</div>', unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# ---------------------------------------------------
# Build Model Input
# ---------------------------------------------------
input_dict = {
    "duration_num": duration_num,
    "cast_size": cast_size,
    "avg_star_power": avg_star_power,
    "max_star_power": max_star_power
}

for col in feature_columns:
    if col.startswith("genre_"):
        input_dict[col] = 0

genre_col = f"genre_{selected_genre}"
if genre_col in input_dict:
    input_dict[genre_col] = 1

input_df = pd.DataFrame([input_dict])
input_df = input_df.reindex(columns=feature_columns, fill_value=0)

# ---------------------------------------------------
# Prediction
# ---------------------------------------------------
probability = model.predict_proba(input_df)[0][1]

# ---------------------------------------------------
# Transparent Gauge
# ---------------------------------------------------
fig = go.Figure(go.Indicator(
    mode="gauge+number",
    value=probability * 100,
    title={"text": "Success Probability (%)", "font": {"color": "white"}},
    gauge={
        "axis": {"range": [0, 100], "tickcolor": "white"},
        "bar": {"color": accent_color},
        "bgcolor": "rgba(0,0,0,0)",
        "borderwidth": 0,
        "steps": [
            {"range": [0, 40], "color": "#333333"},
            {"range": [40, 70], "color": "#555555"},
            {"range": [70, 100], "color": "#777777"}
        ],
    }
))

fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"color": "white"}
)

st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------
# Recommendation
# ---------------------------------------------------
if probability > 0.6:
    st.success("🔥 High Success Potential — Strong Market Positioning")
elif probability > 0.4:
    st.info("⚖ Moderate Success Potential — Strategic Refinement Recommended")
else:
    st.warning("⚠ Low Success Potential — Re-evaluate Creative & Genre Strategy")

st.markdown("---")
st.markdown("Model: Gradient Boosting | Features: Creative Capital + Genre Encoding")
