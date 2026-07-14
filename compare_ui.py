"""Pairwise and consensus comparison views across saved rankings."""

import pandas as pd
import streamlit as st

import db


def _pairwise_tab(card_pool: list[dict], people: list[str]) -> None:
    if len(people) < 2:
        st.info("Need at least two saved rankings to compare. Have more people save a ranking first.")
        return

    name_to_card = {c["name"]: c for c in card_pool}
    col1, col2 = st.columns(2)
    person_a = col1.selectbox("Person A", people, index=0, key="cmp_a")
    person_b = col2.selectbox("Person B", people, index=min(1, len(people) - 1), key="cmp_b")

    if person_a == person_b:
        st.warning("Pick two different people to compare.")
        return

    order_a = db.load_ranking(person_a) or []
    order_b = db.load_ranking(person_b) or []
    id_to_card = {c["id"]: c for c in card_pool}
    rank_a = {cid: i + 1 for i, cid in enumerate(order_a)}
    rank_b = {cid: i + 1 for i, cid in enumerate(order_b)}

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**{person_a}**")
        st.dataframe(
            pd.DataFrame({"Rank": range(1, len(order_a) + 1), "Card": [id_to_card[c]["name"] for c in order_a]}),
            hide_index=True,
            height=500,
        )
    with col2:
        st.markdown(f"**{person_b}**")
        st.dataframe(
            pd.DataFrame({"Rank": range(1, len(order_b) + 1), "Card": [id_to_card[c]["name"] for c in order_b]}),
            hide_index=True,
            height=500,
        )

    st.divider()
    st.subheader("Biggest disagreements")
    common_ids = set(rank_a) & set(rank_b)
    rows = [
        {
            "Card": id_to_card[cid]["name"],
            f"{person_a} rank": rank_a[cid],
            f"{person_b} rank": rank_b[cid],
            "Difference": abs(rank_a[cid] - rank_b[cid]),
        }
        for cid in common_ids
    ]
    diff_df = pd.DataFrame(rows).sort_values("Difference", ascending=False).reset_index(drop=True)
    st.dataframe(diff_df, hide_index=True, height=400)


def _consensus_tab(people: list[str]) -> None:
    all_rankings = db.get_all_rankings()
    if all_rankings.empty:
        st.info("No saved rankings yet.")
        return

    all_rankings = all_rankings.copy()
    all_rankings["rank"] = all_rankings["position"] + 1
    consensus = (
        all_rankings.groupby(["card_id", "card_name"])["rank"]
        .agg(mean_rank="mean", std_dev="std", num_rankers="count")
        .reset_index()
        .sort_values("mean_rank")
        .reset_index(drop=True)
    )
    consensus["consensus_rank"] = consensus.index + 1
    consensus["mean_rank"] = consensus["mean_rank"].round(1)
    consensus["std_dev"] = consensus["std_dev"].round(1)

    st.caption(f"Based on {len(people)} saved ranking(s): {', '.join(people)}")
    st.dataframe(
        consensus[["consensus_rank", "card_name", "mean_rank", "std_dev", "num_rankers"]].rename(
            columns={
                "consensus_rank": "Consensus Rank",
                "card_name": "Card",
                "mean_rank": "Avg Rank",
                "std_dev": "Std Dev",
                "num_rankers": "# Rankers",
            }
        ),
        hide_index=True,
        height=600,
    )


def render(card_pool: list[dict]) -> None:
    people = db.list_people()
    tab1, tab2 = st.tabs(["Pairwise", "Consensus"])
    with tab1:
        _pairwise_tab(card_pool, people)
    with tab2:
        _consensus_tab(people)
