import asyncio
from auth import check_login

import streamlit as st

from agent import ask
from voice import speak, transcribe

st.title("HR/IT Helpdesk")
# Stands in for a real login.
if "employee_id" not in st.session_state:
    with st.form("login"):
        entered_id = st.text_input("Employee ID").strip().upper()
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            if check_login(entered_id, password):
                st.session_state.employee_id = entered_id
                st.rerun()
            st.error("Wrong employee ID or password.")
    st.stop()

employee_id = st.session_state.employee_id
st.sidebar.write(f"Logged in as **{employee_id}**")
if st.sidebar.button("Log out"):
    st.session_state.clear()
    st.rerun()


text_tab, voice_tab = st.tabs(["Type", "Speak"])

with text_tab:
    with st.form("text"):
        question = st.text_input("Your question")
        if st.form_submit_button("Ask") and question:
            with st.spinner("Thinking..."):
                st.write(asyncio.run(ask(question, employee_id)))

with voice_tab:
    recording = st.audio_input("Record your question")
    if recording and st.button("Ask by voice"):
        with st.spinner("Thinking..."):
            question = transcribe(recording.getvalue())
            st.write(f"**You said:** {question}")
            answer = asyncio.run(ask(question, employee_id))
            st.write(answer)
            audio = speak(answer)
        if audio:
            st.audio(audio, format="audio/wav", autoplay=True)
        else:
            st.warning("Could not read this answer aloud accurately, so it is shown as text only.")