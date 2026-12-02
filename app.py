
import streamlit as st
from pathlib import Path

from fs_tools import list_files, read_file
from llm_file_assistant import ask_assistant

st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="📄",
    layout="wide"
)

st.title("AI Resume Assistant")
st.caption("Manage, search and analyze resumes using AI.")

RESUME_DIR = Path("resumes")
RESUME_DIR.mkdir(exist_ok=True)

# Sidebar
with st.sidebar:
    st.header("Resume Management")

    uploaded_files = st.file_uploader(
        "Upload resumes",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            destination = RESUME_DIR / uploaded_file.name

            # Avoid overwriting an existing resume
            if destination.exists():
                st.warning(f"{uploaded_file.name} already exists.")
                continue

            destination.write_bytes(uploaded_file.getvalue())
            st.success(f"Uploaded {uploaded_file.name}")

    st.divider()

    st.subheader("Available Resumes")

    files = list_files("resumes")

    for file in files:
        st.write(f"📄 {file['name']}")

# Dashboard
files = list_files("resumes")

col1, col2 = st.columns(2)

col1.metric("Total Resumes", len(files))
col2.metric("Generated Summaries", len(list_files("output")) if Path("output").exists() else 0)

st.divider()

# Resume preview
with st.expander("View a resume"):
    filenames = [file["name"] for file in files]

    selected_file = st.selectbox(
        "Select resume",
        ["Select a file"] + filenames
    )

    if selected_file != "Select a file":
        result = read_file(f"resumes/{selected_file}")

        if result["success"]:
            st.text_area(
                "Extracted Content",
                result["content"],
                height=250
            )
        else:
            st.error(result["error"])

st.divider()

# AI Chat
st.subheader("Chat with your Resume Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask something about your resumes...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing resumes..."):
            try:
                answer = ask_assistant(prompt)
                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Error: {e}")
