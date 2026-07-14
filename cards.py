"""Fetch and cache the Marvel Super Heroes (MSH) card pool from Scryfall."""

from __future__ import annotations

import requests
import streamlit as st

SET_CODE = "msh"
SEARCH_URL = "https://api.scryfall.com/cards/search"
HEADERS = {"User-Agent": "P1P1-Ranking-App/1.0", "Accept": "*/*"}


def _image_url(card: dict) -> str | None:
    if "image_uris" in card:
        return card["image_uris"].get("normal") or card["image_uris"].get("small")
    faces = card.get("card_faces") or []
    if faces and "image_uris" in faces[0]:
        return faces[0]["image_uris"].get("normal") or faces[0]["image_uris"].get("small")
    return None


def _trim(card: dict) -> dict:
    return {
        "id": card["id"],
        "name": card["name"],
        "mana_cost": card.get("mana_cost") or "",
        "type_line": card.get("type_line") or "",
        "rarity": card.get("rarity") or "",
        "colors": card.get("colors") or card.get("card_faces", [{}])[0].get("colors") or [],
        "collector_number": card.get("collector_number") or "0",
        "oracle_text": card.get("oracle_text")
        or " // ".join(f.get("oracle_text", "") for f in card.get("card_faces") or []),
        "image_url": _image_url(card),
    }


@st.cache_data(ttl=86400, show_spinner="Fetching Marvel Super Heroes card pool from Scryfall...")
def fetch_set_cards(set_code: str = SET_CODE) -> list[dict]:
    """Return all cards in the given set, sorted by collector number."""
    cards: list[dict] = []
    url = SEARCH_URL
    params = {"q": f"set:{set_code}", "unique": "prints", "order": "set"}

    while url:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        cards.extend(_trim(c) for c in data.get("data", []))
        url = data.get("next_page") if data.get("has_more") else None
        params = None  # next_page already includes query params

    def sort_key(c: dict):
        num = "".join(ch for ch in c["collector_number"] if ch.isdigit())
        return int(num) if num else 0

    cards.sort(key=sort_key)
    return cards
