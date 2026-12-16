# Dashboard

A Cloudflare Worker (`src/worker.js`) serves the app (`src/app.html` + `src/app.js`) and stores everything in a Cloudflare D1 database. Tables create themselves on first use.

- **People:** join with your name; the first person to join creates the invite code. Everyone sees everyone's progress, heatmap and streaks.
- **Data:** ticks (with proof links), edits to days and weeks, weekly scorecards, the repo link.
- **Build:** `python3 ../scripts/generate.py` writes `dist/worker.js`. Don't edit `dist/` by hand.
- **Run locally:** `npx wrangler dev` (uses a local database).
- **Deploy:** `npx wrangler deploy` after setting `database_id` in `wrangler.toml`.
