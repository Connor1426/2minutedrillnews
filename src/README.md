# Site source

Everything that builds the site lives here. GitHub is the main copy.

- data.json: every preview and recap
- highlights.json: crazy moments, players of the week, game of the week (newest week first)
- finals.json: extra final scores for the ticker
- teams.json: team stats page (NFL, College Top 25, NBA)
- stadiums.json: stadium facts for the team pages (3D models are in /stadium)
- template.html: the page design
- build.py: `python3 src/build.py` writes src/index.html; copy it to the repo root index.html to publish
- make_pdfs.py: `python3 src/make_pdfs.py pieces.txt outdir` makes Connor's PDFs
- appfeed.py: writes app/feed.json, which the phone app reads to update itself. build.py runs it every time.
- app/: files only the phone app uses (team colors, Spanish recaps, stadium facts, audio list)
