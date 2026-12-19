import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="AI Study Notes Summarizer",
    page_icon="📚",
    layout="centered",
)

st.title("📚 AI Study Notes Summarizer")
st.write("Paste your study notes below and click **Summarize** to get 5 concise bullet points.")

# Read the API key securely from Streamlit Secrets
if "GROQ_API_KEY" not in st.secrets or not st.secrets["GROQ_API_KEY"].strip():
    st.error(
        "Missing `GROQ_API_KEY` in Streamlit Secrets. "
        "Add `GROQ_API_KEY = \"gsk_your_key_here\"` in your app Secrets settings."
    )
    st.stop()

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

notes = st.text_area(
    "Study notes",
    height=260,
    placeholder="Paste lecture notes, textbook paragraphs, or articles here...",
)

model_name = "openai/gpt-oss-20b"

if st.button("Summarize into 5 Bullet Points", type="primary"):
    if not notes.strip():
        st.warning("Please paste some study notes first.")
    else:
        with st.spinner("Summarizing your notes..."):
            try:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a helpful study assistant. Summarize the user's "
                                "study notes into exactly 5 clear, concise bullet points. "
                                "Do not include extra introductory or concluding text."
                            ),
                        },
                        {
                            "role": "user",
                            "content": notes,
                        },
                    ],
                    temperature=0.3,
                )
                summary = response.choices[0].message.content
                st.subheader("5-Point Summary")
                st.markdown(summary)
            except Exception as exc:
                st.error(f"Failed to generate summary: {exc}")
