"""Postgres (Supabase) persistence for per-person card rankings."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from sqlalchemy import text

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS rankings (
    person TEXT NOT NULL,
    card_id TEXT NOT NULL,
    card_name TEXT NOT NULL,
    position INT NOT NULL,
    updated_at TIMESTAMP DEFAULT now(),
    PRIMARY KEY (person, card_id)
);
"""


def get_connection():
    return st.connection("postgresql", type="sql")


def init_db() -> None:
    conn = get_connection()
    with conn.session as session:
        session.execute(text(CREATE_TABLE_SQL))
        session.commit()


def save_ranking(person: str, ordered_cards: list[dict]) -> None:
    """ordered_cards: list of {'id': ..., 'name': ...} in rank order (best first)."""
    conn = get_connection()
    with conn.session as session:
        session.execute(text("DELETE FROM rankings WHERE person = :person"), {"person": person})
        session.execute(
            text(
                "INSERT INTO rankings (person, card_id, card_name, position) "
                "VALUES (:person, :card_id, :card_name, :position)"
            ),
            [
                {"person": person, "card_id": c["id"], "card_name": c["name"], "position": i}
                for i, c in enumerate(ordered_cards)
            ],
        )
        session.commit()
    st.cache_data.clear()


@st.cache_data(ttl=60)
def load_ranking(person: str) -> list[str] | None:
    """Return ordered list of card_id for a person, or None if they have no saved ranking."""
    conn = get_connection()
    df = conn.query(
        "SELECT card_id FROM rankings WHERE person = :person ORDER BY position",
        params={"person": person},
        ttl=0,
    )
    if df.empty:
        return None
    return df["card_id"].tolist()


@st.cache_data(ttl=60)
def list_people() -> list[str]:
    conn = get_connection()
    df = conn.query("SELECT DISTINCT person FROM rankings ORDER BY person", ttl=0)
    return df["person"].tolist()


@st.cache_data(ttl=60)
def get_all_rankings() -> pd.DataFrame:
    conn = get_connection()
    return conn.query("SELECT person, card_id, card_name, position FROM rankings", ttl=0)
