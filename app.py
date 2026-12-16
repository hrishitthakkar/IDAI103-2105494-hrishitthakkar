"""
KhetiSaathi - Smart Farming Assistant
CRS Artificial Intelligence | Generative AI (IDAI103) | FA-2
Hrishit Thakkar (2105494)

A Streamlit web app that sends a farmer's location, crop stage and preferences
to the Gemini API and shows clear, formatted advice with a short "why" for
every suggestion. It also has a built-in feedback checklist and a test log so
outputs can be validated and improved.
"""

from datetime import datetime

import pandas as pd
import streamlit as st
import google.generativeai as genai

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(page_title="KhetiSaathi", page_icon="🌾", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem;}
    .hero {background: linear-gradient(90deg, #2e7d32, #66bb6a); color: white;
           padding: 1.2rem 1.5rem; border-radius: 14px; margin-bottom: 1rem;}
    .hero h1 {margin: 0; font-size: 2rem;}
    .hero p {margin: 0.3rem 0 0 0; opacity: 0.95;}
    .answer {background: #f6fbf4; border-left: 5px solid #2e7d32;
             padding: 1rem 1.2rem; border-radius: 10px;}
    </style>
    <div class="hero">
      <h1>🌾 KhetiSaathi</h1>
      <p>Your AI farming buddy for India, Ghana and Canada. Clear advice, with the reason behind every tip.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session state (simple usage monitoring + test log)
# ---------------------------------------------------------------------------
if "log" not in st.session_state:
    st.session_state.log = []          # every query and its output
if "last" not in st.session_state:
    st.session_state.last = None       # most recent result

# ---------------------------------------------------------------------------
# Sidebar: model settings (used for prompt optimisation tests)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Model settings")
    model_name = st.selectbox(
        "Gemini model",
        ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-1.5-flash"],
        help="The brief mentions Gemini 1.5. If it's not available on your key, use 2.5 Flash.",
    )
    temperature = st.slider(
        "Temperature", 0.0, 1.0, 0.3, 0.1,
        help="Lower = more focused and factual. Higher = more creative.",
    )
    length = st.radio("Answer length", ["Short", "Medium", "Detailed"], index=1)
    max_tokens = {"Short": 500, "Medium": 900, "Detailed": 1500}[length]

    st.divider()
    st.header("📊 Usage")
    st.metric("Questions asked this session", len(st.session_state.log))
    if st.session_state.log:
        countries = pd.Series([r["Country"] for r in st.session_state.log]).value_counts()
        st.bar_chart(countries)

# ---------------------------------------------------------------------------
# Gemini setup
# ---------------------------------------------------------------------------
API_KEY = st.secrets.get("GEMINI_API_KEY", "")
if not API_KEY:
    st.error("No Gemini API key found. Add GEMINI_API_KEY in Streamlit secrets.")
    st.stop()
genai.configure(api_key=API_KEY)

SYSTEM_PROMPT = """You are KhetiSaathi, a friendly farming advisor for small farmers.
Rules:
- Give advice that is specific to the farmer's country, region and season. Never give generic global advice.
- Use simple words a farmer with no technical background can understand.
- Format the answer in Markdown exactly like this:
  ### Quick summary
  One or two sentences.
  ### What to do
  A numbered list of 3 to 5 actions. After each action, add a new line starting with "**Why:**" and one short reason.
  ### Watch out for
  2 or 3 bullet points about risks (pests, weather, water).
- Only suggest pesticides or chemicals that are legal in that country, and always say to follow the label and local guidance.
- If you are not sure about something local, say so and suggest the farmer check with the local agriculture office.
- Do not make up statistics, prices or government schemes."""


def build_prompt(country, region, crop, stage, month, prefs, question):
    prefs_text = ", ".join(prefs) if prefs else "none"
    return (
        f"Farmer location: {region}, {country}\n"
        f"Month: {month}\n"
        f"Crop: {crop or 'not decided yet'}\n"
        f"Crop stage: {stage}\n"
        f"Farming preferences: {prefs_text}\n"
        f"Question: {question}"
    )


def ask_gemini(prompt):
    model = genai.GenerativeModel(model_name, system_instruction=SYSTEM_PROMPT)
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            temperature=temperature, max_output_tokens=max_tokens
        ),
    )
    return response.text


# ---------------------------------------------------------------------------
# Example prompts (one click fills the form)
# ---------------------------------------------------------------------------
EXAMPLES = {
    "🇮🇳 Rajasthan, August": ("India", "Rajasthan", "", "Planning / before sowing", "August",
                              ["Low water use"], "What should I grow this season?"),
    "🇮🇳 Punjab wheat": ("India", "Punjab", "Wheat", "Flowering", "February",
                          [], "How much water does my wheat need right now?"),
    "🇬🇭 Ghana cocoa": ("Ghana", "Ashanti Region", "Cocoa", "Fruiting", "September",
                         ["Organic only"], "How do I protect my cocoa from black pod disease?"),
    "🇬🇭 Northern Ghana maize": ("Ghana", "Northern Region", "Maize", "Seedling", "June",
                                  ["Low budget"], "How should I fertilise my maize?"),
    "🇨🇦 Saskatchewan canola": ("Canada", "Saskatchewan", "Canola", "Seedling", "May",
                                 [], "How do I control flea beetles?"),
    "🇨🇦 Ontario soybean": ("Canada", "Ontario", "Soybean", "Harvest", "October",
                             [], "When is the right time to harvest?"),
}

st.subheader("Try an example")
cols = st.columns(3)
for i, (label, values) in enumerate(EXAMPLES.items()):
    if cols[i % 3].button(label, use_container_width=True):
        (st.session_state.country, st.session_state.region, st.session_state.crop,
         st.session_state.stage, st.session_state.month, st.session_state.prefs,
         st.session_state.question) = values

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
STAGES = ["Planning / before sowing", "Sowing", "Seedling", "Vegetative growth",
          "Flowering", "Fruiting", "Harvest", "After harvest"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

if "month" not in st.session_state:
    st.session_state.month = MONTHS[datetime.now().month - 1]

with st.form("farm_form"):
    c1, c2, c3 = st.columns(3)
    country = c1.selectbox("Country", ["India", "Ghana", "Canada", "Other"], key="country")
    region = c2.text_input("State / region", key="region", placeholder="e.g. Gujarat")
    month = c3.selectbox("Month", MONTHS, key="month")

    c4, c5 = st.columns(2)
    crop = c4.text_input("Crop (leave blank if you haven't decided)", key="crop")
    stage = c5.selectbox("Crop stage", STAGES, key="stage")

    prefs = st.multiselect(
        "Farming preferences",
        ["Organic only", "Low water use", "Low budget", "High yield", "Short duration crop"],
        key="prefs",
    )
    question = st.text_area("Your question", key="question",
                            placeholder="e.g. What should I grow this season?")
    submitted = st.form_submit_button("🌱 Get advice", type="primary", use_container_width=True)

if submitted:
    if not region.strip() or not question.strip():
        st.warning("Please fill in your region and your question.")
    else:
        prompt = build_prompt(country, region.strip(), crop.strip(), stage, month, prefs, question.strip())
        with st.spinner("KhetiSaathi is thinking..."):
            try:
                answer = ask_gemini(prompt)
            except Exception as e:
                st.error(f"Gemini couldn't answer: {e}")
                answer = None
        if answer:
            record = {
                "Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Country": country, "Region": region, "Crop": crop, "Stage": stage,
                "Month": month, "Preferences": ", ".join(prefs), "Question": question,
                "Model": model_name, "Temperature": temperature, "Length": length,
                "Answer": answer,
            }
            st.session_state.log.append(record)
            st.session_state.last = record

# ---------------------------------------------------------------------------
# Output + feedback checklist
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Is the advice specific to the region?",
    "Does every tip have a clear and logical 'why'?",
    "Is the language simple enough for a farmer?",
    "Is it free from generic or overly technical content?",
    "Does it avoid misleading or unsafe advice?",
]

if st.session_state.last:
    rec = st.session_state.last
    st.subheader(f"Advice for {rec['Region']}, {rec['Country']}")
    with st.container(border=True):
        st.markdown(rec["Answer"])

    st.subheader("✅ Rate this answer")
    with st.form("feedback"):
        scores = [st.checkbox(q, key=f"chk_{i}") for i, q in enumerate(CHECKLIST)]
        notes = st.text_input("Notes (what was wrong or could be better?)")
        if st.form_submit_button("Save rating"):
            rec["Checklist score"] = f"{sum(scores)}/{len(CHECKLIST)}"
            for q, s in zip(CHECKLIST, scores):
                rec[q] = "Yes" if s else "No"
            rec["Notes"] = notes
            st.success(f"Saved: {sum(scores)}/{len(CHECKLIST)}")

# ---------------------------------------------------------------------------
# Test log (evidence for validation + optimisation)
# ---------------------------------------------------------------------------
if st.session_state.log:
    with st.expander("📋 Test log (download for your validation report)"):
        df = pd.DataFrame(st.session_state.log)
        st.dataframe(df.drop(columns=["Answer"]), use_container_width=True)
        st.download_button(
            "Download log as CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="khetisaathi_test_log.csv",
            mime="text/csv",
        )

st.caption("KhetiSaathi gives general guidance only. Always check with your local agriculture office before using chemicals or making big decisions.")
