# Fateen | Lotus University Assistant

## Run locally

Use Python 3.11 or 3.12. Open a terminal in this folder:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

Upload `app.py`, `chatbot_engine.py`, `isaa.db`, `requirements.txt`, and `.streamlit/config.toml` to the root of your GitHub repository. The `.streamlit` folder is hidden on some systems; include it for the native theme. Create a Streamlit app from your repo and select `app.py` as the entry point. No external API key is required.

The database in this package was rebuilt from the provided `build_database(20261214-035614).ipynb`. It has 2,400 FAQ rows, 1,621 distinct intents and 24,000 question variants. The original uploaded database was incompatible with the supplied engine (missing `intent_faq_id`). The supplied engine is unchanged. The mascot is embedded in app.py from the provided screenshot.

Latest Updates shows locally stored reference metadata; there is no live announcements source. Answers and fallback behavior come from the original TF-IDF engine, not an external generative AI model. No student chat history is written to the database.
