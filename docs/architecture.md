# RechargeMe Architecture

## Overview

RechargeMe follows a **single-backend, multi-client monorepo architecture**:

```text
React Web Application (frontend/) ───┐
                                     ├── FastAPI REST API (backend/) ─── MongoDB Atlas (2dsphere)
React Native Mobile App (mobile/) ───┘               │
                                                     ├── Geoapify / OpenRouteService / Nominatim (Geo Proxy)
                                                     ├── Cloudinary (Optional Media Uploads)
                                                     └── Resend (Optional Transactional Email)
```

### Key Architectural Principles

1. **Centralized Backend Authority**: Neither the React web app nor the future React Native mobile app connects directly to MongoDB Atlas or holds third-party API secrets.
2. **Platform-Independent REST API**: Identical JSON REST routes, HTTP status codes, consistent error envelope (`{ "error": { "code", "message", "details" }, "detail" }`), and Bearer JWT tokens work seamlessly for browsers and mobile secure storage (`Expo SecureStore`).
3. **Geospatial Engine**: MongoDB Atlas `2dsphere` index on `chargers.location` (`GeoJSON Point [lng, lat]`) queried via `$geoNear` aggregation for radius discovery, sorting, and filtering.
4. **Location Privacy by Design**:
   - Public `/api/chargers/nearby` and `/api/chargers/{id}` responses return **deterministically jittered coordinates** (HMAC-SHA256 seeded per listing, inside the lender's configured `privacy_radius_meters`), rounded distances (0.1 km), and `area_label` only.
   - `meeting_instructions`, exact coordinates, and phone numbers (if opted-in) are unlocked **strictly** for the owner or a borrower whose request status is `approved` or `active`.
   - `/api/geo/route?charger_id=...` applies the same privacy gate so routing cannot leak hidden locations.
5. **PIN-Verified Exchange Lifecycle**:
   - Passwords hashed with **Argon2id**.
   - 4-digit Pickup and Return PINs are stored hashed (HMAC-SHA256) and authenticated-encrypted (never plaintext), revealed strictly to the authorized borrower during the valid state, capped at 5 failed attempts, and wiped after state transition.
   - Atomic `find_one_and_update` charger status lock prevents double-booking races.

## Future Expansion Hooks

The modular service layer cleanly isolates future modules without changing core schemas:
- **Partner Venue Verification**: Extend `users.venue_type` with a `verified_badge` workflow and venue hours collection.
- **Approved-Request WebSocket Chat**: Add `app/api/routes/ws.py` keyed by `request_id` authorized strictly for `approved`/`active` participants.
- **IoT Smart Locker Integration**: Add a `locker_service.py` adapter translating locker slot telemetry into `chargers.status` updates.
- **Rewards & Deposit Escrow**: Plug payment intent/escrow hooks into `request_service.approve_request` and `verify_return_pin` for `deposit`/`paid` sharing types.
