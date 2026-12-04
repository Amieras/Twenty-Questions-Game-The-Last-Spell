# The Last Spell — Twenty Questions

A student full-stack adaptation of the supplied 8-page Twenty Questions assignment. The game keeps the original ten secrets, 20-move limit, one hint after 10 moves, answer schema, and code-owned win/loss decisions. The theme is a cinematic midnight-blue wizard duel. Unofficial fan-made educational project; not affiliated with or endorsed by Warner Bros. or J.K. Rowling.

## Stack
- Python 3.12, FastAPI, LangChain, LangGraph
- Nuxt 4 / Vue 3 frontend
- PostgreSQL 17 (Docker Compose, isolated volume and host port 5433)
- Optional per-player BYOK: OpenAI or Google Gemini; fake practice mode is the default

## Important game rules
- Secret selection, category, guess correctness, move count, hint eligibility, hint-name safety and win/loss are Python-owned.
- Host answers are constrained to `yes`, `no`, `sometimes`, `unclear`; invalid model output falls back to `unclear`.
- Each question, guess or hint consumes one move. A correct guess wins immediately. Move 20 without a win reveals the answer.
- Hint is once-only and unlocks after 10 used moves.
- A wrong guess advances Voldemort by 100 metres; questions and hints do not. This is visual game metadata and does not change the original win/loss rule.
- Ask/guess input is 2–200 characters.

## Start locally (recommended first run)
1. Create backend environment:
   ```bash
   cd backend
   conda create -n mystery_club python=3.12 -y
   conda activate mystery_club
   pip install -r requirements.txt
   cp .env.example .env
   ```
2. Generate secrets (run in a separate terminal or Python prompt):
   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Put the generated value into `BYOK_ENCRYPTION_KEY` in `backend/.env`; also replace `APP_SECRET_KEY` with a long random value.
3. Start the isolated database and app stack from the project root:
   ```bash
   cd ..
   docker compose up -d db
   ```
   Ensure `DATABASE_URL` in backend/.env points to `localhost:5433` and the password matches `POSTGRES_PASSWORD` in the compose file.
4. In terminal 1, run backend from `backend/`:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
5. To play the terminal practice version, from `backend/` run `python play.py`.
6. In terminal 2, run Nuxt from `frontend/`:
   ```bash
   npm install
   npm run dev -- --port 3001
   ```
7. Open http://localhost:3001. Backend health: http://127.0.0.1:8000/api/health

## Docker full stack
Copy `backend/.env.example` to `backend/.env`, set the secrets and `DATABASE_URL` can be overridden by Compose. Then run from project root:
```bash
POSTGRES_PASSWORD='choose-a-local-password' docker compose up --build
```
Open http://localhost:3001. PostgreSQL binds only to 127.0.0.1:5433. The Compose project has its own named volume `mystery_club_pgdata` and does not target or alter the existing Langfuse containers.

## Password reset
Forgot-password creates a random, one-time token with a 30-minute expiry, stored only as a SHA-256 hash. In development only, the API returns `dev_reset_token` so you can complete the flow locally. Production email delivery is not wired: set `APP_ENV=production` only after connecting an email provider; never expose reset tokens in production API responses. Password reset tokens are invalidated after use. A user who has forgotten their password must complete reset before they can authenticate again.

## BYOK
Open Profile → AI Key. Choose OpenAI or Gemini and enter a model ID and API key. The key is encrypted with Fernet using `BYOK_ENCRYPTION_KEY`; the API only returns a masked indicator. Removing the key restores practice mode. Provider usage charges belong to the player's provider account. Use limited-scope keys and provider spending controls.

## Tests
From `backend/` with the Python 3.12 environment active:
```bash
pytest -q
```
The included tests cover core rules. Before submission, expand integration tests to cover the full API, password reset, provider encryption, 20-move loss, hint timing, and browser Host/Origin handling as required by the handout.

## Ports / existing Docker services
- Nuxt: 3001 (Langfuse uses 3000)
- FastAPI: 8000
- This project's PostgreSQL: 5433 (Langfuse Postgres uses 5342; local Postgres may use 5432)
- No existing Langfuse container is stopped, removed or reconfigured.

## Important limitations before public deployment
This is a development/student project, not a production security audit. Add email delivery, HTTPS, rate limiting, CSRF protections appropriate to the chosen auth transport, session revocation, database migrations (Alembic), monitoring and a privacy policy before public deployment. When PostgreSQL is configured, LangGraph uses `PostgresSaver` with one thread per game; SQLAlchemy also stores game summaries and scores. SQLite development fallback uses `InMemorySaver`.
