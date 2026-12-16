# Backend Implementation Checklist — ABES Mess Coupon System

This file is the single source of truth for tracking backend implementation progress.

## Step 0: Preflight and plan
- [x] Check Python, pip, git, Docker, PostgreSQL, and gh availability
- [x] Read frontend contract files (`src/services/mockApi.js`, `src/data/*.js`, `src/utils/generateToken.js`, `src/utils/constants.js`, `README.md`)
- [x] Create `backend/CHECKLIST.md` and `backend/ASSUMPTIONS.md`
- [x] Commit, push `step-00-plan`, and merge into `main`

## Step 1: Scaffold
- [ ] Create Python virtual environment in `backend/.venv`
- [ ] Create `requirements.txt` and `requirements-dev.txt` with pinned versions
- [ ] Scaffold Django 5 project (`config/`) and all apps (`accounts`, `plans`, `menu`, `bookings`, `coupons`, `feedback`, `notifications`, `reports`, `ai`, `core`)
- [ ] Configure `config/settings.py` from environment variables (`DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL`, `CORS_ALLOWED_ORIGINS`, `DEMO_MODE`, `GEMINI_API_KEY`, `GEMINI_EMBED_MODEL`, `GEMINI_CHAT_MODEL`, `EMBED_DIM`, `QR_TOKEN_TTL_SECONDS`)
- [ ] Create `.env.example`, `backend/.gitignore`, `pytest.ini`, `ruff.toml`
- [ ] Configure DRF defaults (JWT auth, camelCase renderer/parser, pagination, throttling, drf-spectacular)
- [ ] Implement `/api/health` endpoint
- [ ] Run `python manage.py check` and `ruff check`
- [ ] Commit, push `step-01-scaffold`, and merge into `main`

## Step 2: Database
- [ ] Create `backend/docker-compose.yml` with `pgvector/pgvector:pg16`
- [ ] Wire `DATABASE_URL` to PostgreSQL
- [ ] Create migration enabling the `vector` extension
- [ ] Verify `SELECT extname FROM pg_extension` shows `vector`
- [ ] Commit, push `step-02-database`, and merge into `main`

## Step 3: Models and admin
- [ ] Implement `accounts.User` custom user model (email as username)
- [ ] Implement `plans.MealPlan`, `plans.Subscription`, `plans.Payment`
- [ ] Implement `menu.MenuItem`
- [ ] Implement `bookings.Booking`
- [ ] Implement `coupons.Coupon`, `coupons.Scan`
- [ ] Implement `feedback.Feedback`, `feedback.Complaint`
- [ ] Implement `notifications.Notification`
- [ ] Implement `ai.FeedbackEmbedding`, `ai.MenuEmbedding` with `VectorField(dimensions=EMBED_DIM)` and HNSW index
- [ ] Generate and apply migrations
- [ ] Register all models in Django Admin with list filters and search
- [ ] Commit, push `step-03-models`, and merge into `main`

## Step 4: Auth and users
- [ ] Implement `/api/auth/login`, `/api/auth/register`, `/api/auth/me`, `/api/auth/forgot-password`
- [ ] Implement `/api/users/me` profile update
- [ ] Implement role-based permission classes (`IsStudent`, `IsStaff`, `IsManager`, `IsAdminRole`, `IsOwnerOrRole`)
- [ ] Implement Admin user CRUD (`/api/admin/users`, `/api/admin/users/:id`, `/api/admin/users/:id/toggle-status`)
- [ ] Write and pass tests for all role permissions and auth endpoints
- [ ] Commit, push `step-04-auth`, and merge into `main`

## Step 5: Plans, subscriptions, payments
- [ ] Implement `/api/plans` list endpoint
- [ ] Implement `/api/subscriptions/buy` with mock payment record and receipt (`transactionId`, `amountPaid`, `paymentMethod`, updated `mealsLeft`)
- [ ] Handle plan expiry and balance updates
- [ ] Write and pass tests for plans and subscription purchase
- [ ] Commit, push `step-05-plans`, and merge into `main`

## Step 6: Menu, slots, bookings
- [ ] Implement `/api/menu?day=` and manager CRUD (`/api/menu/dishes`, `/api/menu/dishes/:id`)
- [ ] Implement `/api/bookings` (role-scoped GET, student POST with cut-off, mealsLeft, slot capacity, duplicate checks)
- [ ] Implement `/api/bookings/:id/skip` (PATCH) and `/api/bookings/:id` (DELETE) with cut-off enforcement
- [ ] Write and pass tests for cut-off, capacity, no meals left, and duplicate booking
- [ ] Commit, push `step-06-bookings`, and merge into `main`

## Step 7: QR coupons and scanning
- [ ] Implement `/api/coupons/generate` using HMAC signed token (`TimestampSigner`) with 60s TTL
- [ ] Implement `/api/coupons/verify` with atomic `transaction.atomic()` + `select_for_update()`, returning `VALID`, `ALREADY_USED`, `EXPIRED`, `NOT_BOOKED`
- [ ] Log every scan in `coupons.Scan`
- [ ] Implement `/api/students/:id/history` endpoint (with rating support if needed)
- [ ] Write and pass tests for `VALID`, `ALREADY_USED`, `EXPIRED`, `NOT_BOOKED`, tampered token, other student's token, and concurrency
- [ ] Commit, push `step-07-coupons`, and merge into `main`

## Step 8: Feedback, complaints, notifications
- [ ] Implement `/api/feedback` (POST student, GET role-scoped)
- [ ] Implement `/api/feedback/tickets/:id` (PATCH manager reply and status update)
- [ ] Implement `/api/notifications`, `/api/notifications/:id/read`, `/api/notifications/read-all`
- [ ] Create notifications automatically on booking, coupon used, ticket reply, and plan purchase
- [ ] Write and pass tests for feedback, complaints, and notifications
- [ ] Commit, push `step-08-feedback-notifications`, and merge into `main`

## Step 9: Reports, admin tools and seed data
- [ ] Implement `/api/analytics/reports` computed from real DB data
- [ ] Implement `/api/admin/reset` (`DEMO_MODE=true` only)
- [ ] Implement idempotent `seed_demo` management command matching frontend seed data
- [ ] Write and pass tests for reports, reset, and `seed_demo`
- [ ] Commit, push `step-09-reports-seed`, and merge into `main`

## Step 10: AI embeddings, feedback search and summary
- [ ] Implement `google-genai` client wrapper with graceful 503 degradation when `GEMINI_API_KEY` is missing
- [ ] Implement synchronous embedding pipeline on feedback/complaint/menu save + `embed_all` command
- [ ] Implement `/api/ai/feedback/search?q=` using pgvector cosine similarity
- [ ] Implement `/api/ai/feedback/summary` returning top positive themes, top complaints, and 3 action suggestions as JSON
- [ ] Write and pass tests with mocked Gemini client
- [ ] Commit, push `step-10-ai-feedback`, and merge into `main`

## Step 11: AI menu assistant (RAG)
- [ ] Implement `/api/ai/assistant` with pgvector menu retrieval, strict RAG prompt, input length cap, throttling, and no personal data sent
- [ ] Write and pass tests with mocked Gemini client (including "I don't know" and missing-key 503 paths)
- [ ] Commit, push `step-11-ai-assistant`, and merge into `main`

## Step 12: Hardening and quality
- [ ] Verify CORS limited to env origins and production security headers when `DEBUG=false`
- [ ] Configure structured logging
- [ ] Verify DRF throttling with tests
- [ ] Verify OpenAPI docs at `/api/docs/`
- [ ] Run `pytest --cov` (target >= 80% on services and views) and `ruff check`
- [ ] Commit, push `step-12-hardening`, and merge into `main`

## Step 13: Deployment files and docs
- [ ] Write `backend/README.md` with Render deployment instructions and local PowerShell setup
- [ ] Update root `README.md` with a "Backend" section linking to `backend/README.md`
- [ ] Commit, push `step-13-docs`, and merge into `main`

## Step 14: Frontend integration (Phase B)
- [ ] Add `src/services/apiClient.js` with JWT storage, refresh, and error mapping
- [ ] Update `src/services/mockApi.js` to call backend when `VITE_USE_MOCK` is not `'true'`
- [ ] Update root `.env.example` with `VITE_USE_MOCK` and `VITE_API_URL`
- [ ] Verify `npm run build` passes
- [ ] Commit, push `step-14-frontend-integration`, and merge into `main`

## Step 15: Final verification
- [ ] Run full `pytest` suite
- [ ] Start server, call `/api/health` and `/api/docs/`
- [ ] Run `seed_demo`, log in as each demo role, run full end-to-end flow (register, buy plan, book, generate QR, verify, history)
- [ ] Update final checklist and commit/push if needed
