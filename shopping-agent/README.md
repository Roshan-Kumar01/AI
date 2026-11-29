# ShopMate AI Shopping Agent

**Live app:** [Open ShopMate](https://roshan-shopping-agent.streamlit.app/)

A Streamlit shopping chat prototype powered by LangChain and Groq's `openai/gpt-oss-120b`. The local SQLite catalog is seeded on first run. Product recommendations use live SQL filters and review averages; an order is created only when the user explicitly asks to buy an unambiguous catalog item. Orders are inserted into the `orders` table.

## Run it

1. Install [uv](https://docs.astral.sh/uv/).
2. Copy `.env.example` to `.env` and set `GROQ_API_KEY` to a GroqCloud API key.
3. Run `uv sync`.
4. Run `uv run streamlit run app.py`.

The default database path is `resources/store.db`. Set `DB_PATH` to use another SQLite file. The database can also be initialized manually with `uv run python -m src.setup_db`.
