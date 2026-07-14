"""Lightweight vanilla-JS drag-and-drop list with lazy hover-image previews.

Built as a minimal Streamlit static component (no React/build step) because the
off-the-shelf streamlit-sortables component only supports plain-text items and
defaults to a horizontal layout, neither of which fit a fast, image-preview
ranking list of 450+ cards.
"""

from __future__ import annotations

import os

import streamlit.components.v1 as components

_component_func = components.declare_component(
    "card_sorter", path=os.path.join(os.path.dirname(__file__), "frontend")
)


def card_sorter(
    pool_items: list[dict], ranked_items: list[dict], key: str | None = None
) -> list[str] | None:
    """Two-box drag-and-drop: an unranked pool and a growing ranked list.

    pool_items / ranked_items: list of {'id': str, 'name': str, 'image': str | None}.
    Dragging a card from the pool into the ranking (or reordering/removing within the
    ranking) returns the new ranked id order. Reordering within the pool alone has no
    effect since pool order isn't meaningful. Returns None before any interaction.
    """
    return _component_func(pool=pool_items, ranked=ranked_items, key=key, default=None)
