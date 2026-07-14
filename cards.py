"""Fetch and cache the Marvel Super Heroes (MSH) card pool from Scryfall."""

from __future__ import annotations

import requests
import streamlit as st

SET_CODES = ("msh", "mar")  # main set + Marvel Universe bonus sheet found in MSH boosters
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


def _fetch_one_set(set_code: str) -> list[dict]:
    cards: list[dict] = []
    url = SEARCH_URL
    params = {"q": f"set:{set_code}", "unique": "cards", "order": "set"}

    while url:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        cards.extend(_trim(c) for c in data.get("data", []))
        url = data.get("next_page") if data.get("has_more") else None
        params = None  # next_page already includes query params

    return cards


@st.cache_data(ttl=86400, show_spinner="Fetching Marvel Super Heroes card pool from Scryfall...")
def fetch_set_cards(set_codes: tuple[str, ...] = SET_CODES) -> list[dict]:
    """Return all cards across the given sets, deduped by id and sorted by collector number."""
    cards: list[dict] = []
    seen_ids: set[str] = set()
    for set_code in set_codes:
        for card in _fetch_one_set(set_code):
            if card["id"] not in seen_ids:
                seen_ids.add(card["id"])
                cards.append(card)

    def sort_key(c: dict):
        num = "".join(ch for ch in c["collector_number"] if ch.isdigit())
        return int(num) if num else 0

    cards.sort(key=sort_key)
    return cards
