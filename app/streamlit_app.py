"""EchoPath UI v2. Run: python -m streamlit run app/streamlit_app.py"""

import streamlit as st
from recommender import get_recommendations

st.set_page_config(page_title="EchoPath | Music Discovery", page_icon="🎧", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #F9F6F4; color: #171728; }
.block-container { max-width: 1120px; padding-top: 2rem; padding-bottom: 3rem; }
h1, h2, h3 { color: #25213B; }
[data-testid="stSidebar"] { background: #FFFFFF; }
[data-testid="stMetric"] {
    background: #FFFFFF; border: 1px solid #E7DCD5;
    border-radius: 14px; padding: 14px 16px; min-width: 0;
}
[data-testid="stMetricLabel"] { font-size: .85rem; }
[data-testid="stMetricValue"] { font-size: clamp(1.2rem, 2vw, 1.7rem); overflow-wrap: anywhere; }
div.stButton > button[kind="primary"] {
    background: #6038E8; border-color: #6038E8; color: white;
    border-radius: 10px; font-weight: 650;
}
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }
.echopath-score {
    display: inline-block; background: #EEE9FF; color: #4824B8;
    padding: .45rem .85rem; border-radius: 10px;
    font-size: 1.1rem; font-weight: 750; white-space: nowrap;
}
.echopath-eyebrow { color: #6038E8; font-weight: 700; letter-spacing: .04em; }
</style>
""", unsafe_allow_html=True)

USERS = {
    "Ana (U001)": "U001", "Bruno (U002)": "U002", "Clara (U003)": "U003",
    "Daniel (U004)": "U004", "Elena (U005)": "U005", "Felipe (U006)": "U006",
    "Gabriela (U007)": "U007", "Hugo (U008)": "U008", "Isabela (U009)": "U009",
    "Joao (U010)": "U010",
}

with st.sidebar:
    st.header("Your music profile")
    selected = st.selectbox("Choose a listener", list(USERS), index=2)
    limit = st.slider("Number of recommendations", min_value=1, max_value=10, value=10)
    run = st.button("Find my music", type="primary", use_container_width=True)
    st.caption("Hybrid v3 · Content 40% · Listening 30% · Collaborative 30%")

st.title("🎧 EchoPath")
st.caption("Explainable music discovery powered by graph relationships")
st.write("Discover music through shared genres, moods, listening patterns, and similar listeners.")

if run:
    with st.spinner("Exploring the music graph..."):
        try:
            recommendations = get_recommendations(USERS[selected], limit)
        except Exception:
            st.error("Recommendations could not be loaded. Check your local Neo4j connection and project files.")
            st.stop()

    if not recommendations:
        st.info("No recommendations are available for this listener yet.")
    else:
        name = selected.split(" (")[0]
        st.subheader(f"Recommendations for {name}")
        metric_a, metric_b = st.columns(2)
        metric_a.metric("Songs discovered", str(len(recommendations)))
        metric_b.metric("Top hybrid score", f"{float(recommendations[0]['hybridScore']):.3f}")
        st.caption("Model: Hybrid v3. Scores are relative ranking values, not probabilities of liking a song.")

        for position, row in enumerate(recommendations, start=1):
            title = row["recommendedSong"]
            score = float(row["hybridScore"])
            with st.container(border=True):
                st.markdown(f'<div class="echopath-eyebrow">RECOMMENDATION {position:02d}</div>', unsafe_allow_html=True)
                st.markdown(f"### {title}")
                st.markdown(f'<span class="echopath-score">Hybrid score · {score:.3f}</span>', unsafe_allow_html=True)
                st.write("")
                st.markdown("**Why this song?**")
                st.write(row["explanation"])
                st.progress(max(0.0, min(1.0, score)))
                with st.expander("View recommendation signals"):
                    st.write(f"Genre matches: {row['genreScore']}")
                    st.write(f"Mood matches: {row['moodScore']}")
                    st.write(f"Collaborative score: {row['collaborativeScore']}")
                    st.write(f"Normalized content: {float(row['contentNormalized']):.3f}")
                    st.write(f"Normalized listening: {float(row['listeningNormalized']):.3f}")
                    st.write(f"Normalized collaborative: {float(row['collaborativeNormalized']):.3f}")
else:
    st.info("Choose a listener and select **Find my music** to begin.")

st.divider()
st.caption("EchoPath is a portfolio prototype using fictional listening data. Recommendations are experimental and have not been validated against real listener satisfaction.")
