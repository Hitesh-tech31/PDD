# RechargeMe API Documentation

Interactive OpenAPI documentation is served automatically when the backend runs:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

Base URL: `http://localhost:8000/api`

## Authentication & Error Format

Protected endpoints expect:
```http
Authorization: Bearer <access_token>
```

Standard error response:
```json
{
  "error": {
    "code": "CONFLICT",
    "message": "Another session is already approved or active for this charger.",
    "details": null
  },
  "detail": "Another session is already approved or active for this charger."
}
```

## Endpoints

### Health
- `GET /health` — Reports API status, database connectivity (`200` when connected, `503` when degraded), and integration flags.

### Auth (`/auth`)
- `POST /auth/register` — Register user (`name`, `email`, `password`, optional `phone`, `default_area`, `venue_type`). Returns token pair + private user profile.
- `POST /auth/login` — Authenticate with email/password. Returns `access_token`, `refresh_token`, `expires_in`, `user`.
- `POST /auth/refresh` — Rotate opaque refresh token (includes reuse detection).
- `POST /auth/logout` — Revoke refresh token (or all active tokens for user).
- `POST /auth/forgot-password` — Trigger password reset email (or console link in dev mode).
- `POST /auth/reset-password` — Reset password using token and revoke active sessions.
- `GET /auth/me` — Retrieve authenticated user's private profile.

### Users (`/users`)
- `GET /users/profile` — Get current user profile.
- `PUT /users/profile` — Update name, bio, phone, default area, venue type, avatar URL, and `preferences`.
- `POST /users/upload-avatar` — Multipart image upload via Cloudinary proxy.
- `PUT /users/change-password` — Update password (verifies current password and revokes refresh tokens).
- `DELETE /users/account` — Delete account (blocked with `409` if approved/active sessions exist).
- `GET /users/export` — Export personal data as JSON (excludes password hashes and PIN secrets).

### Chargers (`/chargers`)
- `POST /chargers/` — Create listing (`latitude`, `longitude`, `area_label`, `meeting_instructions`, `device_type`, `connector_types`, `wattage`, optional `capacity_mah`, `sharing_type`, `price_amount`).
- `POST /chargers/upload-image` — Multipart charger photo upload via Cloudinary proxy.
- `GET /chargers/nearby` — Geospatial `2dsphere` discovery. Query params: `lat`, `lng`, `radius_km`, `connector_type`, `device_type`, `sharing_type`, `min_wattage`, `max_wattage`, `status`, `min_rating`, `q`, `limit`.
- `GET /chargers/mine` — Authenticated owner's listings (exact coordinates + meeting instructions).
- `GET /chargers/{charger_id}` — Listing detail (exact only for owner or approved/active borrower).
- `PUT /chargers/{charger_id}` — Update owned listing (`403` for non-owners).
- `PATCH /chargers/{charger_id}/status` — Toggle `available | in_use | offline` (blocked during active session).
- `DELETE /chargers/{charger_id}` — Delete listing (blocked if approved/active request exists).

### Borrow Requests (`/requests`)
- `POST /requests/` — Create borrow request (`charger_id`, `requested_duration_minutes`, `needed_connector`, optional `message`).
- `GET /requests/incoming` — Lender's incoming requests (`?status=all|pending|approved|active|completed|declined|cancelled`).
- `GET /requests/outgoing` — Borrower's outgoing requests (includes `pickup_pin` when `approved`, `return_pin` when `active`).
- `GET /requests/{request_id}` — Participant-only request detail.
- `PATCH /requests/{request_id}/approve` — Lender approves pending request, generates 4-digit Pickup PIN, prevents double-booking.
- `PATCH /requests/{request_id}/decline` — Lender declines pending/approved request.
- `PATCH /requests/{request_id}/cancel` — Borrower cancels pending/approved request.
- `POST /requests/{request_id}/verify-pickup` — Lender verifies `{ "pin": "1234" }`, locks charger `in_use`, activates session, generates Return PIN.
- `POST /requests/{request_id}/verify-return` — Lender verifies `{ "pin": "5678" }`, marks `completed`, restores charger `available`.

### Reviews (`/reviews`)
- `POST /reviews/` — Submit mutual review (`request_id`, `rating` 1-5, `tags`, optional `comment`). Recalculates reviewee `trust_score`.
- `GET /reviews/user/{user_id}` — Public trust summary, star distribution, top tags, and reviews.
- `GET /reviews/request/{request_id}` — Participant-only reviews for a specific session.

### Geo Proxy (`/geo`)
- `GET /geo/search?q=...&limit=5` — Address autocomplete (Geoapify → OpenRouteService → Nominatim fallback).
- `GET /geo/reverse?lat=...&lng=...` — Reverse geocode coordinates to public area label.
- `GET /geo/route?from_lat=...&from_lng=...&charger_id=...` — Walking route distance, ETA, and Leaflet polyline (privacy-gated when `charger_id` is provided).

### Analytics (`/analytics`)
All endpoints accept optional `start_date`, `end_date` (ISO-8601), and `scope=personal|community`.
- `GET /analytics/overview`
- `GET /analytics/sessions?granularity=daily|weekly|monthly`
- `GET /analytics/connectors`
- `GET /analytics/peak-hours`
- `GET /analytics/impact`

### Dashboard (`/dashboard`)
- `GET /dashboard/summary`
- `GET /dashboard/active-session`
- `GET /dashboard/recent-activity?limit=8`
- `GET /dashboard/insights`
