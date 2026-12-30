"""Step 8: web chat.

Run from the project root: python -m streamlit run src/app.py
"""
import hmac
import logging

import streamlit as st
import yaml

from src import config
from src.ask import answer
from src.embedding import get_model

EXAMPLES = "Ai dời đô về Thăng Long? · Who was the first king of the Ly dynasty?"


@st.cache_resource(show_spinner="Loading the embedding model...")
def load_model():
    return get_model()


@st.cache_data
def load_periods() -> dict[str, str]:
    """Map article title to period slug, in chronological order."""
    sources = yaml.safe_load(config.SOURCES_FILE.read_text(encoding="utf-8"))["articles"]
    return {source["title"]: source["period"] for source in sources}


def require_login() -> None:
    if st.session_state.get("logged_in"):
        return
    if not config.APP_PASSWORD:
        st.error("APP_PASSWORD is not set, so the app stays locked.")
        st.stop()
    with st.form("login"):
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in"):
            if hmac.compare_digest(password.encode(), config.APP_PASSWORD.encode()):
                st.session_state.logged_in = True
                st.rerun()
            st.error("Wrong password")
    st.stop()


def show_sources(hits: list[dict]) -> None:
    if not hits:
        return
    with st.expander(f"Sources ({len(hits)})"):
        for number, hit in enumerate(hits, start=1):
            st.markdown(f"**[{number}]** [{hit['title']} > {hit['section']}]({hit['url']})")
            st.caption(hit["text"].split("\n", 1)[1])


def main() -> None:
    st.set_page_config(page_title="Vietnam History Chat", page_icon="📜")
    st.title("Vietnam History Chat")
    require_login()
    load_model()

    periods = load_periods()
    with st.sidebar:
        article = st.selectbox("Search in", ["All periods", *periods])
        if st.button("Clear chat"):
            st.session_state.messages = []
        st.caption("Each question is answered on its own, so name the people you mean. "
                   "Source: Vietnamese Wikipedia (CC BY-SA). Check the sources.")

    messages = st.session_state.setdefault("messages", [])
    if not messages:
        st.info(f"Ask in Vietnamese or English. {EXAMPLES}")
    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            show_sources(message.get("hits", []))

    question = st.chat_input("Your question", max_chars=500)
    if not question:
        return
    messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching and answering..."):
                text, hits = answer(question, period=periods.get(article))
        except Exception:
            logging.exception("Question failed")  # details stay in the server log
            st.error("Could not reach the search or AI service. Please try again.")
            return
        st.markdown(text)
        show_sources(hits)
    messages.append({"role": "assistant", "content": text, "hits": hits})


main()
