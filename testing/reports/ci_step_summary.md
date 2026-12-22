# ⚡ RechargeMe — Automated QA, E2E & Load Testing Summary

**Deployable Status:** 🟢 DEPLOYABLE (READY) &nbsp;|&nbsp; **Executed:** `2026-12-22 21:40:22 UTC` &nbsp;|&nbsp; **Total Cases:** `391/391 Passed`

| Suite / Report | Total | Passed | Failed | Key Metric | Status |
|---|---:|---:|---:|---|---|
| **Report 1 — Master QA Suite** (Unit, Validation, Functional, UI/UX, Deployment) | 359 | 359 | 0 | `100.0%` | ✅ PASS |
| **Report 2 — Selenium Headless Chrome Web E2E** | 14 | 14 | 0 | `100.0%` | ✅ PASS |
| **Report 3 — Mobile Appium Suite & API E2E** *(Node.js specs + live API)* | 18 | 18 | 0 | `100.0%` | ✅ PASS |
| **Report 4 — Baseline Load Test** (`300 VUs · 65.47s`) | 2215 req | 2215 | 0 | `33.83 req/s` · Avg `6801.0ms` | ✅ PASS |

### Report 1 Category Breakdown

| Category | Total | Passed | Failed | Pass Rate |
|---|---:|---:|---:|---:|
| Unit Testing | 80 | 80 | 0 | `100.0%` |
| Validation Testing | 71 | 71 | 0 | `100.0%` |
| Functional Testing | 101 | 101 | 0 | `100.0%` |
| UI/UX Testing | 64 | 64 | 0 | `100.0%` |
| Deployment Testing | 43 | 43 | 0 | `100.0%` |

<details>
<summary><strong>Report 1 - Master QA Suite (359/359 Passed)</strong></summary>

| ID | Module | Test Case | Expected | Status | ms |
|---|---|---|---|---|---:|
| `UT-001` | Security | Argon2id hash uses $argon2id$ prefix | Starts with $argon2id$ | ✅ PASS | 0.01 |
| `UT-002` | Security | Argon2id hashes are salted (non-deterministic) | Two hashes differ | ✅ PASS | 172.15 |
| `UT-003` | Security | verify_password accepts correct password | Returns True | ✅ PASS | 183.57 |
| `UT-004` | Security | verify_password rejects wrong password | Returns False | ✅ PASS | 168.68 |
| `UT-005` | Security | verify_password handles empty password safely | Returns False | ✅ PASS | 147.95 |
| `UT-006` | Security | verify_password handles corrupt hash safely | Returns False | ✅ PASS | 0.02 |
| `UT-007` | Security | verify_password is case-sensitive | Returns False | ✅ PASS | 152.49 |
| `UT-008` | Security | password_needs_rehash returns False for fresh hash | Returns False | ✅ PASS | 0.09 |
| `UT-009` | Security | password_needs_rehash returns True for corrupt hash | Returns True | ✅ PASS | 0.01 |
| `UT-010` | JWT | create_access_token returns 3-segment JWT | 3 dot-separated parts | ✅ PASS | 0.01 |
| `UT-011` | JWT | decode_access_token returns sub claim | sub == u123 | ✅ PASS | 0.0 |
| `UT-012` | JWT | decode_access_token returns email claim | email == u@example.com | ✅ PASS | 0.0 |
| `UT-013` | JWT | decode_access_token sets type=access | type == access | ✅ PASS | 0.0 |
| `UT-014` | JWT | decode_access_token includes unique jti | jti len >= 16 | ✅ PASS | 0.0 |
| `UT-015` | JWT | Two access tokens have distinct jti values | jti1 != jti2 | ✅ PASS | 0.46 |
| `UT-016` | JWT | create_access_token supports extra claims | role == admin | ✅ PASS | 0.43 |
| `UT-017` | JWT | Expired access token raises ExpiredSignatureError | Raises error | ✅ PASS | 0.38 |
| `UT-018` | JWT | Tampered JWT signature rejected | Raises InvalidTokenError | ✅ PASS | 0.21 |
| `UT-019` | JWT | Wrong JWT type claim rejected | Raises InvalidTokenError | ✅ PASS | 0.39 |
| `UT-020` | Tokens | Opaque token is URL-safe and long | len >= 60 | ✅ PASS | 0.0 |
| `UT-021` | Tokens | Opaque tokens are unique | op1 != op2 | ✅ PASS | 0.0 |
| `UT-022` | Tokens | hash_opaque_token is deterministic per purpose | Equal hashes | ✅ PASS | 0.07 |
| `UT-023` | Tokens | hash_opaque_token domain-separates purposes | refresh != reset | ✅ PASS | 0.05 |
| `UT-024` | Tokens | hash_opaque_token returns 64-char SHA-256 hex | len == 64 | ✅ PASS | 0.03 |
| `UT-025` | PIN Crypto | generate_handover_pin returns 4 digits | All 50 match ^\d{4}$ | ✅ PASS | 0.03 |
| `UT-026` | PIN Crypto | generate_handover_pin preserves randomness | >30 unique out of 50 | ✅ PASS | 0.04 |
| `UT-027` | PIN Crypto | verify_pin accepts matching PIN and context | True | ✅ PASS | 0.03 |
| `UT-028` | PIN Crypto | verify_pin trims whitespace safely | True | ✅ PASS | 0.03 |
| `UT-029` | PIN Crypto | verify_pin rejects wrong PIN | False | ✅ PASS | 0.03 |
| `UT-030` | PIN Crypto | verify_pin rejects wrong context ID | False | ✅ PASS | 0.03 |
| `UT-031` | PIN Crypto | verify_pin rejects empty PIN or hash | False | ✅ PASS | 0.0 |
| `UT-032` | PIN Crypto | encrypt_pin does not store plaintext PIN | '7316' not in ciphertext | ✅ PASS | 0.0 |
| `UT-033` | PIN Crypto | decrypt_pin round-trips exact PIN | 7316 | ✅ PASS | 0.07 |
| `UT-034` | PIN Crypto | decrypt_pin fails on wrong context (MAC check) | None | ✅ PASS | 0.04 |
| `UT-035` | PIN Crypto | decrypt_pin fails on corrupted ciphertext | None | ✅ PASS | 0.03 |
| `UT-036` | PIN Crypto | decrypt_pin handles None/short string | None | ✅ PASS | 0.01 |
| `UT-037` | PIN Crypto | encrypt_pin uses fresh random nonce each call | enc1 != enc2 | ✅ PASS | 0.07 |
| `UT-038` | Geo Utils | haversine_km returns 0 for identical points | 0.0 km | ✅ PASS | 0.02 |
| `UT-039` | Geo Utils | haversine_km Bengaluru->Chennai ~290 km | 285–295 km | ✅ PASS | 0.01 |
| `UT-040` | Geo Utils | haversine_km is symmetric | d(A,B)==d(B,A) | ✅ PASS | 0.01 |
| `UT-041` | Geo Utils | haversine_km handles 1 km distance accurately | 0.95–1.15 km | ✅ PASS | 0.01 |
| `UT-042` | Geo Utils | estimate_walking_eta_minutes returns >= 1 for 0 km | 1 min | ✅ PASS | 0.01 |
| `UT-043` | Geo Utils | estimate_walking_eta_minutes ~16 min for 1 km | 14–18 min | ✅ PASS | 0.01 |
| `UT-044` | Geo Utils | round_public_distance_km rounds to nearest 0.1 km | 1.24->1.2, 1.26->1.3 | ✅ PASS | 0.01 |
| `UT-045` | Geo Privacy | jitter_coordinates is deterministic per entity | j1 == j2 | ✅ PASS | 0.01 |
| `UT-046` | Geo Privacy | jitter_coordinates differs across entities | j1 != j3 | ✅ PASS | 0.0 |
| `UT-047` | Geo Privacy | jitter_coordinates offsets away from exact pin | dist >= 100m | ✅ PASS | 0.02 |
| `UT-048` | Geo Privacy | jitter_coordinates stays within privacy radius | dist <= 260m | ✅ PASS | 0.01 |
| `UT-049` | Geo Privacy | jitter_coordinates clamps radius min 100m | valid bounds | ✅ PASS | 0.04 |
| `UT-050` | Geo Privacy | jitter_coordinates clamps radius max 1000m | valid bounds | ✅ PASS | 0.03 |
| `UT-051` | Geo Privacy | jitter_coordinates respects lat [-90,90] near pole | abs(lat)<=90 | ✅ PASS | 0.03 |
| `UT-052` | Mongo Utils | parse_object_id parses valid hex string | Returns ObjectId | ✅ PASS | 0.02 |
| `UT-053` | Mongo Utils | parse_object_id raises HTTP 400 on invalid id | HTTP 400 | ✅ PASS | 0.04 |
| `UT-054` | Mongo Utils | utc_now returns timezone-aware UTC datetime | tzinfo == utc | ✅ PASS | 0.01 |
| `UT-055` | Mongo Utils | ensure_utc attaches UTC to naive datetime | tzinfo == utc | ✅ PASS | 0.01 |
| `UT-056` | Mongo Utils | ensure_utc returns None for None | None | ✅ PASS | 0.0 |
| `UT-057` | Mongo Utils | str_id converts ObjectId and None safely | Hex / '' | ✅ PASS | 0.01 |
| `UT-058` | Constants | DEVICE_TYPES has 5 supported types | len == 5 | ✅ PASS | 0.0 |
| `UT-059` | Constants | CONNECTOR_TYPES has 6 supported types | len == 6 | ✅ PASS | 0.0 |
| `UT-060` | Constants | SHARING_TYPES has free/deposit/paid | Exact tuple | ✅ PASS | 0.0 |
| `UT-061` | Constants | CHARGER_STATUSES has available/in_use/offline | Exact tuple | ✅ PASS | 0.0 |
| `UT-062` | Constants | REQUEST_STATUSES has 6 lifecycle states | len == 6 | ✅ PASS | 0.0 |
| `UT-063` | Constants | VENUE_TYPES has 5 venue badges | len == 5 | ✅ PASS | 0.0 |
| `UT-064` | Constants | REVIEW_TAGS has 5 quick tags | len == 5 | ✅ PASS | 0.0 |
| `UT-065` | Constants | MAX_PIN_ATTEMPTS equals 5 | 5 | ✅ PASS | 0.0 |
| `UT-066` | Models | build_user_doc normalizes email to lowercase | ada@example.com | ✅ PASS | 0.0 |
| `UT-067` | Models | build_user_doc sets is_lender True for cafe | True | ✅ PASS | 0.0 |
| `UT-068` | Models | default_preferences hides phone by default | False | ✅ PASS | 0.0 |
| `UT-069` | Models | serialize_user_private omits hashed_password | Key absent | ✅ PASS | 0.02 |
| `UT-070` | Models | serialize_user_public omits email and phone | Keys absent | ✅ PASS | 0.02 |
| `UT-071` | Models | serialize_user_public includes phone when opted in | Phone included | ✅ PASS | 0.01 |
| `UT-072` | Models | build_charger_doc stores GeoJSON [lng, lat] order | [77.5946, 12.9716] | ✅ PASS | 0.01 |
| `UT-073` | Models | build_charger_doc deduplicates connector_types | len == 2 | ✅ PASS | 0.0 |
| `UT-074` | Models | build_charger_doc forces price_amount=0 for free | 0.0 | ✅ PASS | 0.0 |
| `UT-075` | Models | serialize_charger hides meeting_instructions publicly | None | ✅ PASS | 0.0 |
| `UT-076` | Models | serialize_charger reveals exact coords when authorized | Exact True | ✅ PASS | 0.03 |
| `UT-077` | Models | serialize_borrow_request exposes Pickup PIN to borrower | 1234 | ✅ PASS | 0.11 |
| `UT-078` | Models | serialize_borrow_request hides Pickup PIN from lender | None | ✅ PASS | 0.03 |
| `UT-079` | Models | build_review_doc deduplicates tags | ['Friendly'] | ✅ PASS | 0.0 |
| `UT-080` | Models | serialize_review returns reviewer metadata | rating=5 | ✅ PASS | 0.01 |
| `VT-081` | Auth Schema | RegisterRequest accepts valid payload | Valid | ✅ PASS | 0.53 |
| `VT-082` | Auth Schema | RegisterRequest rejects short name (1 char) | ValidationError | ✅ PASS | 0.3 |
| `VT-083` | Auth Schema | RegisterRequest rejects overly long name (>80) | ValidationError | ✅ PASS | 0.21 |
| `VT-084` | Auth Schema | RegisterRequest rejects invalid email syntax | ValidationError | ✅ PASS | 0.13 |
| `VT-085` | Auth Schema | RegisterRequest rejects .local email TLD | ValidationError | ✅ PASS | 0.21 |
| `VT-086` | Auth Schema | RegisterRequest rejects empty email | ValidationError | ✅ PASS | 0.06 |
| `VT-087` | Auth Schema | RegisterRequest rejects password < 8 chars | ValidationError | ✅ PASS | 0.18 |
| `VT-088` | Auth Schema | RegisterRequest rejects letters-only password | ValidationError | ✅ PASS | 0.17 |
| `VT-089` | Auth Schema | RegisterRequest rejects digits-only password | ValidationError | ✅ PASS | 0.2 |
| `VT-090` | Auth Schema | RegisterRequest rejects invalid venue_type | ValidationError | ✅ PASS | 0.27 |
| `VT-091` | Auth Schema | RegisterRequest accepts all 5 venue_types | All accepted | ✅ PASS | 0.98 |
| `VT-092` | Auth Schema | RegisterRequest rejects phone > 24 chars | ValidationError | ✅ PASS | 0.2 |
| `VT-093` | Auth Schema | RegisterRequest rejects default_area > 120 chars | ValidationError | ✅ PASS | 0.17 |
| `VT-094` | Auth Schema | LoginRequest rejects empty password | ValidationError | ✅ PASS | 0.17 |
| `VT-095` | Auth Schema | LoginRequest rejects invalid email | ValidationError | ✅ PASS | 0.11 |
| `VT-096` | Auth Schema | RefreshTokenRequest rejects short token | ValidationError | ✅ PASS | 0.02 |
| `VT-097` | Auth Schema | LogoutRequest accepts missing refresh_token | Valid | ✅ PASS | 0.02 |
| `VT-098` | Auth Schema | ForgotPasswordRequest rejects invalid email | ValidationError | ✅ PASS | 0.07 |
| `VT-099` | Auth Schema | ResetPasswordRequest rejects weak password | ValidationError | ✅ PASS | 0.04 |
| `VT-100` | Auth Schema | ResetPasswordRequest rejects short token | ValidationError | ✅ PASS | 0.03 |
| … | *+259 more cases in downloadable Excel artifact* | | | | |

> Full Excel report with all 359+ rows & charts is attached as artifact **`1-RechargeMe-Master-QA-Report`**.
</details>

<details>
<summary><strong>Report 2 - Selenium Headless Chrome Web E2E & UI/UX Cases (14/14 Passed)</strong></summary>

| ID | Module | Test Case | Expected | Status | ms |
|---|---|---|---|---|---:|
| `SEL-001` | Selenium E2E · Landing | Landing page loads with RechargeMe hero CTA | Hero text visible | ✅ PASS | 3370.33 |
| `SEL-002` | Selenium E2E · Landing | Features and 4-step workflow sections render | All sections present | ✅ PASS | 111.51 |
| `SEL-003` | Selenium E2E · Auth | Register lender account through live UI form | Redirect to /dashboard | ✅ PASS | 3475.25 |
| `SEL-004` | Selenium E2E · Chargers | Create Recharge Point via simplified 3-step modal | Listing saved in Atlas | ✅ PASS | 2590.14 |
| `SEL-005` | Selenium E2E · Chargers | One-click availability toggle works live | Status toggles cleanly | ✅ PASS | 2421.31 |
| `SEL-006` | Selenium E2E · Explore | Explore Map finds chargers via Show All Areas | Owner sees Your Listing | ✅ PASS | 1732.05 |
| `SEL-007` | Selenium E2E · Explore | Switch between List, Map, and Split view modes | Leaflet map renders | ✅ PASS | 1171.49 |
| `SEL-008` | Selenium E2E · Explore | Open Filters drawer and reset filters | Filter controls responsive | ✅ PASS | 373.26 |
| `SEL-009` | Selenium E2E · Analytics | Analytics page loads Community scope & Recharts | All charts visible | ✅ PASS | 2606.08 |
| `SEL-010` | Selenium E2E · Profile/Settings | Profile trust card and Settings controls load | Pages accessible | ✅ PASS | 1735.81 |
| `SEL-011` | Selenium E2E · Auth | Sign out redirects to /login and rejects invalid credentials | Error banner displayed | ✅ PASS | 1690.29 |
| `SEL-012` | Selenium E2E · Borrow Flow | Borrower discovers charger & submits borrow request via UI | Pending in Outgoing | ✅ PASS | 6058.93 |
| `SEL-013` | Selenium E2E · PIN & Review | Approved PIN unlock, handover lifecycle, and Rate Exchange UI | Status=Reviewed | ✅ PASS | 14111.25 |
| `SEL-014` | Selenium E2E · Responsive | Mobile viewport (390x844) renders drawer nav cleanly | Mobile nav visible | ✅ PASS | 1468.91 |

> Download Excel + Chrome proof screenshots from artifact **`2-RechargeMe-Web-E2E-Report`**.
</details>

<details>
<summary><strong>Report 3 - Mobile Appium & API E2E Cases (18/18 Passed)</strong></summary>

> *Note: Runs Appium Node.js spec syntax/config checks plus live Mobile REST API E2E journey on Ubuntu CI (no Android emulator attached on runner).*

| ID | Module | Test Case | Expected | Status | ms |
|---|---|---|---|---|---:|
| `MOB-001` | Appium Specs (Node.js) | Syntax check: wdio.conf.js | Exit 0 | ✅ PASS | 272.68 |
| `MOB-002` | Appium Specs (Node.js) | Syntax check: specs/01_auth.spec.js | Exit 0 | ✅ PASS | 164.97 |
| `MOB-003` | Appium Specs (Node.js) | Syntax check: specs/02_explore_map.spec.js | Exit 0 | ✅ PASS | 189.7 |
| `MOB-004` | Appium Specs (Node.js) | Syntax check: specs/03_chargers_crud.spec.js | Exit 0 | ✅ PASS | 177.0 |
| `MOB-005` | Appium Specs (Node.js) | Syntax check: specs/04_requests_pins_profile.spec.js | Exit 0 | ✅ PASS | 189.13 |
| `MOB-006` | Appium Config | testing/appium/package.json declares Appium + WDIO | Valid devDeps | ✅ PASS | 0.88 |
| `MOB-007` | Expo Mobile Config | mobile/app.json declares location & SecureStore | Valid config | ✅ PASS | 0.98 |
| `MOB-008` | Mobile Client Contract | SecureStore + 401 refresh rotation implemented | Verified | ✅ PASS | 1.18 |
| `MOB-009` | Mobile API E2E | Register mobile lender account | 201 | ✅ PASS | 798.69 |
| `MOB-010` | Mobile API E2E | Register mobile borrower account | 201 | ✅ PASS | 627.33 |
| `MOB-011` | Mobile API E2E | SecureStore refresh-token rotation works | 200 rotated | ✅ PASS | 226.43 |
| `MOB-012` | Mobile API E2E | Create recharge point (mobile 3-step payload) | 201 | ✅ PASS | 138.84 |
| `MOB-013` | Mobile API E2E | Explore nearby?all_locations=true returns masked pin | 200 masked | ✅ PASS | 113.87 |
| `MOB-014` | Mobile API E2E | Toggle charger availability Online/Offline | 200 | ✅ PASS | 531.08 |
| `MOB-015` | Mobile API E2E | Full PIN handover borrow lifecycle | Completed | ✅ PASS | 2991.14 |
| `MOB-016` | Mobile API E2E | Mutual review updates lender trust score | 5.0 | ✅ PASS | 801.06 |
| `MOB-017` | Mobile API E2E | Dashboard & Analytics endpoints return live data | 200 | ✅ PASS | 789.08 |
| `MOB-018` | Mobile API E2E | Export personal data JSON excludes secrets | 200 sanitized | ✅ PASS | 465.53 |

> Download Excel report from artifact **`3-RechargeMe-Mobile-Appium-Report`**.
</details>

<details>
<summary><strong>Report 4 - Baseline Load & Endpoint SLA Checks (300 VUs · 60s) — 33.83 req/s, 0.0% err</strong></summary>

| Metric | Value |
|---|---|
| Virtual Users | **300** |
| Duration | **65.47s** |
| Total Requests | **2215** (`2215` OK / `0` Failed) |
| Error Rate | **0.0%** |
| Requests per Second (RPS) | **33.83 req/sec** |
| Min / P50 / Avg | **43.22 ms** / **5272.45 ms** / **6801.0 ms** |
| P95 / P99 / Max | **18572.22 ms** / **27022.98 ms** / **37199.24 ms** |

| Endpoint | Requests | RPS | Error % | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GET /api/health` | 813 | 12.42 | 0.0% | 145.56 | 6434.33 | 17785.79 | 33404.44 |
| `GET /api/chargers/nearby (Bengaluru 5km)` | 647 | 9.88 | 0.0% | 197.83 | 7006.72 | 19292.76 | 36536.0 |
| `GET /api/chargers/nearby (All Areas)` | 528 | 8.06 | 0.0% | 159.64 | 7174.27 | 18945.31 | 37199.24 |
| `GET /openapi.json` | 227 | 3.47 | 0.0% | 43.22 | 6659.67 | 18677.14 | 36449.59 |

> Download full 5-second time-series Excel chart report from artifact **`4-RechargeMe-Baseline-Load-Report`**.
</details>
