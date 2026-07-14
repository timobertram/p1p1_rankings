import streamlit as st

import cards
import compare_ui
import db
import ranking_ui

st.set_page_config(page_title="P1P1 Ranking", layout="wide")

db.init_db()
card_pool = cards.fetch_set_cards()

st.title("P1P1 Ranking — Marvel Super Heroes")

with st.sidebar:
    st.header("Who are you?")
    existing = db.list_people()
    choice = st.selectbox("Existing name", ["<new person>"] + existing)
    if choice == "<new person>":
        person = st.text_input("Enter your name").strip()
    else:
        person = choice
    st.caption(f"{len(card_pool)} cards loaded from Marvel Super Heroes + bonus sheet.")

if not person:
    st.info("Enter your name in the sidebar to start ranking cards.")
    st.stop()

tab_rank, tab_compare = st.tabs(["Rank", "Compare"])
with tab_rank:
    ranking_ui.render(person, card_pool)
with tab_compare:
    compare_ui.render(card_pool)
