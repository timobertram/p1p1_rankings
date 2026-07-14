# P1P1 Ranking — Marvel Super Heroes (MSH)

Rank every card in the Magic: The Gathering "Marvel Super Heroes" (MSH) set via drag-and-drop,
save your ranking under your name, and compare it against other drafters before the event.

## 1. Set up a free database (Supabase)

Rankings are stored in Postgres so they persist across app restarts/redeploys.

1. Create a free project at https://supabase.com.
2. In your project, go to **Project Settings → Database → Connection string** and copy the
   **Session pooler** connection string (port `5432`). Fill in your database password.
3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste the connection
   string in as the `url` value. This file is gitignored — never commit it.

The `rankings` table is created automatically the first time the app runs.

## 2. Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the sidebar, enter your name, and start dragging cards in the **Rank** tab to build your
ranking (use the search/color/rarity filters to narrow the list — with 453 cards, filtering makes
dragging much easier). Click **Save ranking** to persist it.

Once at least two people have saved rankings, use the **Compare** tab to see a side-by-side
comparison with a biggest-disagreements table, or the group consensus ranking.

## 3. Deploy to Streamlit Community Cloud

1. Push this project to a GitHub repo (secrets.toml is gitignored, so it won't be committed).
2. Go to https://share.streamlit.io, create a new app pointing at your repo and `app.py`.
3. In the app's **Settings → Secrets**, paste the same contents as your local `secrets.toml`.
4. Deploy. Share the app URL with your draft group so everyone can rank and compare.

## Notes

- Card data is pulled live from the [Scryfall API](https://scryfall.com) (set code `msh`) and
  cached for 24 hours.
- Everyone identifies themselves by typing/selecting a name in the sidebar — there's no
  password/auth, so keep the app URL within your draft group.
