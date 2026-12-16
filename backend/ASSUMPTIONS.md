# Backend Assumptions & Engineering Decisions

This document records all engineering choices and environment assumptions made during the development of the ABES Mess Coupon System backend.

## 1. Environment & Tooling
- **Python Version**: Preflight check showed Python `3.13.7` is installed on the host (`py -0` reported no 3.11/3.12 installations). The backend virtual environment (`backend/.venv`) uses Python 3.13.7 with compatible Django 5.1+ and psycopg 3.2+ packages.
- **GitHub CLI (`gh`)**: `gh` is not installed on the host. Therefore, branches are merged into `main` locally using `git merge --no-ff` and pushed to `origin main`.
- **Docker**: `docker` is not installed on the host, while `psql (PostgreSQL) 17.10` is installed locally. `backend/docker-compose.yml` is still provided for containerized workflows using `pgvector/pgvector:pg16`, and local PostgreSQL 17.10 will be checked in Step 2.

## 2. API & Data Contract Alignment
- **CamelCase JSON**: `djangorestframework-camel-case` (`CamelCaseJSONRenderer` and `CamelCaseJSONParser`) is configured globally in DRF so that all request payloads and response bodies use camelCase (e.g., `mealsLeft`, `rollNo`, `menuName`, `isVeg`, `cutoffTime`), matching `src/services/mockApi.js` and `src/data/*.js`.
- **User IDs & String IDs**: The frontend uses string-based IDs in seed data (e.g., `usr-student-1`, `plan-monthly`, `menu-mon-lunch`, `bk-101`). To maintain seamless compatibility with both seed data and new records, primary keys use UUIDs or slug/string IDs where appropriate, or `CharField` / `UUIDField` serialized as strings. Using `UUIDField` for transactional models (`Booking`, `Coupon`, `Scan`, `Feedback`, `Complaint`, `Notification`, `Subscription`, `Payment`) and `SlugField`/`CharField` or `UUIDField` for `User` and `MealPlan` ensures clean REST URLs.
- **Date & Time Cut-offs**: Meal cut-off times (e.g., `06:30` for Breakfast, `11:00` for Lunch, `16:00` for Snacks, `18:30` for Dinner) are evaluated against the server's configured timezone (`Asia/Kolkata`, matching ABES Engineering College in Ghaziabad).
- **Slot Capacity**: Each `MenuItem` has a `slot_capacity` (default `140` per time slot, matching `AdminSettings.jsx` and `ManagerBookings.jsx`).
- **QR Token Security**: `/api/coupons/generate` issues an HMAC-signed token using Django's `TimestampSigner` containing `bookingId`, `studentId`, and issue timestamp, valid for `QR_TOKEN_TTL_SECONDS` (default `60`). For smooth demo/simulation compatibility in staff scanner, `/api/coupons/verify` accepts both the signed token and (for staff simulation UI) a `bookingId` when `DEMO_MODE=true` or explicitly passed as `token`. In production (`DEMO_MODE=false`), only valid signed tokens are accepted.

## 3. AI & Gemini Integration
- **SDK**: Uses the official `google-genai` SDK (`from google import genai`).
- **Configurable Models**: Defaults in settings are `GEMINI_EMBED_MODEL=gemini-embedding-001`, `GEMINI_CHAT_MODEL=gemini-2.5-flash`, and `EMBED_DIM=768` (passing `output_dimensionality=EMBED_DIM` to `embed_content`), all overridable via environment variables.
- **Graceful Degradation**: If `GEMINI_API_KEY` is empty or unset, AI endpoints (`/api/ai/feedback/search`, `/api/ai/feedback/summary`, `/api/ai/assistant`) return HTTP `503` with `{"detail": "AI features are not configured"}`. Synchronous embedding calls on model saves catch exceptions so AI outages never block core mess operations.

## 4. Pagination & Compatibility
- Standard DRF `PageNumberPagination` (`page_size=20`, `page_size_query_param='pageSize'`) is enabled on list endpoints that can grow (`history`, `users`, `feedback`, `scans`).
- For frontend compatibility in Phase B (`apiClient.js`), paginated responses return `{ count, next, previous, results }` and `apiClient.js` unwraps `.results` when an array is expected by existing UI components.
