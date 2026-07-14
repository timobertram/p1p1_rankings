"""Two-box ranking UI: drag cards out of an unranked pool into your ranking."""

from __future__ import annotations

import streamlit as st

import db
from card_sorter import card_sorter


def _init_order(person: str, card_pool: list[dict]) -> None:
    if st.session_state.get("ranking_person") == person:
        return

    all_ids = {c["id"] for c in card_pool}
    saved = db.load_ranking(person) or []
    order = [cid for cid in saved if cid in all_ids]

    st.session_state.ranking_order = order
    st.session_state.ranking_person = person


def render(person: str, card_pool: list[dict]) -> None:
    id_to_card = {c["id"]: c for c in card_pool}
    _init_order(person, card_pool)
    order: list[str] = st.session_state.ranking_order
    ranked_set = set(order)

    st.caption(
        "Drag cards from the unranked pool into your ranking. Reorder within your "
        "ranking any time, or drag a card back out to the pool to un-rank it. "
        "Hover a card to preview its image."
    )

    col1, col2, col3 = st.columns([2, 1, 1])
    search = col1.text_input("Search the pool by name", key="rank_search")
    all_colors = ["W", "U", "B", "R", "G"]
    colors = col2.multiselect("Colors", all_colors, key="rank_colors")
    all_rarities = sorted({c["rarity"] for c in card_pool})
    rarities = col3.multiselect("Rarity", all_rarities, key="rank_rarities")

    def passes(cid: str) -> bool:
        c = id_to_card[cid]
        if search and search.lower() not in c["name"].lower():
            return False
        if colors and not (set(c["colors"]) & set(colors)):
            return False
        if rarities and c["rarity"] not in rarities:
            return False
        return True

    pool_ids = [c["id"] for c in card_pool if c["id"] not in ranked_set]
    visible_pool_ids = [cid for cid in pool_ids if passes(cid)]

    filter_note = (
        f"{len(pool_ids)} cards unranked"
        if len(visible_pool_ids) == len(pool_ids)
        else f"{len(visible_pool_ids)} of {len(pool_ids)} unranked cards match filters"
    )
    st.caption(f"{filter_note} · {len(order)} ranked so far")

    if pool_ids and not visible_pool_ids:
        st.info("No unranked cards match the current filters.")
    elif len(visible_pool_ids) > 150:
        st.warning(f"{len(visible_pool_ids)} cards match — narrow the filters to browse more easily.")

    pool_items = [
        {"id": cid, "name": id_to_card[cid]["name"], "image": id_to_card[cid]["image_url"]}
        for cid in visible_pool_ids
    ]
    ranked_items = [
        {"id": cid, "name": id_to_card[cid]["name"], "image": id_to_card[cid]["image_url"]}
        for cid in order
    ]

    # Key is tied only to `person`, not the filters: changing the key remounts the
    # component as a brand-new widget instance (return value resets to None), which
    # was silently discarding in-flight drags whenever a filter changed right after
    # a drop. The pool display still updates live from fresh args on every rerun
    # regardless of key, so filters never needed to force a remount.
    new_ranked_ids = card_sorter(pool_items, ranked_items, key=f"sorter_{person}")

    if new_ranked_ids is not None and new_ranked_ids != order:
        # This call to card_sorter() necessarily rendered the component with the
        # *pre-drag* order - we can't know the new order until it returns. Without
        # rerunning, that stale pre-drag order is left as the last thing sent to the
        # browser and never gets corrected, which is what was reverting/corrupting
        # drags. Updating session_state and rerunning immediately pushes the real,
        # post-drag order back down on the very next pass.
        st.session_state.ranking_order = new_ranked_ids
        st.rerun()

    st.divider()
    col_save, col_clear = st.columns([1, 1])
    if col_save.button("Save ranking", type="primary"):
        ordered_cards = [id_to_card[cid] for cid in st.session_state.ranking_order]
        db.save_ranking(person, ordered_cards)
        # The sidebar's "Existing name" list is built from db.list_people() at the
        # TOP of app.py, before this button's click is even handled - so on this
        # same run it's already stale. st.toast() survives one rerun, so the
        # confirmation is still visible after st.rerun() refreshes the sidebar.
        st.toast(f"Saved ranking for {person} ({len(ordered_cards)} of {len(card_pool)} cards ranked).")
        st.rerun()

    if col_clear.button("Clear ranking"):
        st.session_state.ranking_order = []
        st.toast("Cleared ranking. Click 'Save ranking' to persist the empty ranking.")
        st.rerun()
