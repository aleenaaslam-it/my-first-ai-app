import streamlit as st
from groq import Groq

MODEL_NAME = "openai/gpt-oss-20b"

MODES = {
    "5-Bullet Summary": {
        "description": "Distills your notes into 5 crisp, high-signal bullet points.",
        "button_label": "Generate 5-Bullet Summary",
        "spinner": "Summarizing your notes into 5 bullet points...",
        "heading": "5-Bullet Summary",
        "prompt": (
            "You are a helpful study assistant. Summarize the user's study notes "
            "into exactly 5 clear, concise bullet points. Do not include any "
            "introductory or concluding text."
        ),
    },
    "Exam Key Terms": {
        "description": "Extracts essential vocabulary, concepts, and formulas with brief definitions.",
        "button_label": "Extract Exam Key Terms",
        "spinner": "Extracting exam key terms and definitions...",
        "heading": "Exam Key Terms",
        "prompt": (
            "You are an exam preparation tutor. Extract the most important key terms, "
            "concepts, or formulas from the user's study notes. Present each as a "
            "bullet point in the format **Term**: short, clear definition. "
            "Do not include extra introductory or concluding text."
        ),
    },
    "3-Question Self-Test": {
        "description": "Builds 3 multiple-choice practice questions with an answer key at the bottom.",
        "button_label": "Create 3-Question Self-Test",
        "spinner": "Building your 3-question self-test...",
        "heading": "3-Question Self-Test",
        "prompt": (
            "You are a strict, helpful tutor. Create 3 multiple-choice practice "
            "questions (A, B, C, D) based only on the user's study notes. "
            "List the 3 questions first, then add a horizontal rule (---) and "
            "an **Answer Key** section at the bottom with brief explanations."
        ),
    },
}

st.set_page_config(
    page_title="AI Study Notes Studio",
    page_icon="📚",
    layout="wide",
)

# Subtle native-friendly styling without injecting raw text blocks
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 2.5rem;
            max-width: 960px;
        }
        div[data-testid="stMetric"] {
            background-color: rgba(128, 128, 128, 0.08);
            padding: 0.75rem 1rem;
            border-radius: 0.65rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar controls
with st.sidebar:
    st.header("Study Controls")
    selected_mode = st.radio(
        "Choose a Study Mode",
        options=list(MODES.keys()),
        help="Switch between summarizing, extracting vocabulary, or self-testing.",
    )
    st.caption(MODES[selected_mode]["description"])

    st.divider()
    st.markdown("**Model & Setup**")
    st.write(f"Model: `{MODEL_NAME}`")
    st.write('Auth: `st.secrets["GROQ_API_KEY"]`')

# Main header
st.title("📚 AI Study Notes Studio")
st.caption(
    f"Portfolio-ready study assistant powered by Groq (`{MODEL_NAME}`) — "
    f"Active mode: **{selected_mode}**"
)

# Validate Streamlit Secrets before calling the API
api_key = st.secrets.get("GROQ_API_KEY", "")
if not isinstance(api_key, str) or not api_key.strip():
    st.error(
        "Missing `GROQ_API_KEY` in Streamlit Secrets. Add "
        '`GROQ_API_KEY = "gsk_your_key_here"` in your Secrets settings '
        "before generating study output."
    )
    st.stop()

client = Groq(api_key=api_key.strip())

# Notes input area
notes = st.text_area(
    "Paste your study notes",
    height=260,
    placeholder=(
        "Example: Mitosis is cell division that produces two genetically identical "
        "daughter cells across prophase, metaphase, anaphase, and telophase..."
    ),
)

# Word & character count hints
words = notes.split()
word_count = len(words)
char_count = len(notes)

metric_col1, metric_col2, metric_col3 = st.columns(3)
metric_col1.metric("Words", word_count)
metric_col2.metric("Characters", char_count)
metric_col3.metric("Study Mode", selected_mode)

mode_config = MODES[selected_mode]
generate_clicked = st.button(
    mode_config["button_label"],
    type="primary",
    use_container_width=True,
)

if generate_clicked:
    if not notes.strip():
        st.warning("Please paste some study notes first so I have material to work with.")
    elif word_count < 10:
        st.info("Your notes are very short—adding a bit more detail will improve results.")
    else:
        with st.spinner(mode_config["spinner"]):
            try:
                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[
                        {"role": "system", "content": mode_config["prompt"]},
                        {"role": "user", "content": notes.strip()},
                    ],
                    temperature=0.3,
                )
                output_text = (response.choices[0].message.content or "").strip()

                if not output_text:
                    st.warning("The model returned an empty response. Please try again.")
                else:
                    st.divider()
                    st.subheader(mode_config["heading"])
                    st.markdown(output_text)
                    st.download_button(
                        label="Download Output (.md)",
                        data=output_text,
                        file_name=f"{selected_mode.lower().replace(' ', '_')}.md",
                        mime="text/markdown",
                    )
            except Exception as exc:
                st.error(
                    "Could not complete the request from Groq. Please verify your "
                    "API key, network connection, or rate limits."
                )
                with st.expander("Technical error details"):
                    st.code(str(exc))
