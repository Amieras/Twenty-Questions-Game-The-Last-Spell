# Build and verification status

## Included
- Original ten secret objects, aliases, categories and facts from the uploaded assignment starter.
- Python-owned game rules, 20-move limit, hint after 10 moves, one-time hint guard, answer reveal at move 20, and constrained host response schema.
- LangGraph conditional routing and PostgreSQL checkpointer for PostgreSQL deployments; in-memory checkpointer for SQLite practice/development fallback.
- Terminal practice game (`backend/play.py`).
- FastAPI registration/login/profile/password reset/game/history/leaderboard/BYOK endpoints.
- PostgreSQL Compose service on host port 5433, separate from the existing Langfuse stack.
- Nuxt 4 frontend, midnight-blue theme, game arena, curse-distance indicator, victory/defeat effects, profile and AI-key settings.

## Verified in the build workspace
- Python source compilation: passed.
- Rules unit tests: 4 passed.

## Not verified in this workspace
- Full graph/API tests: LangGraph and provider packages were not preinstalled, and package installation could not reach the package index in this isolated environment.
- Nuxt production build: npm dependency installation timed out because external package registry access was unavailable.
- PostgreSQL/Docker integration: not executed in this workspace.

Run the complete setup on the Mac using the commands in `README.md`, then run `pytest -q` from `backend/` and `npm run build` from `frontend/`. Treat this as a complete project scaffold with verified core rules, not as a production-audited or fully end-to-end-tested deployment.
