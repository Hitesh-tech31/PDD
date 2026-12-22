## RechargeMe — Automated QA & 4 Separate Deliverable Reports

**Deployable Status:** 🟢 DEPLOYABLE (READY) &nbsp;|&nbsp; **Executed:** `2026-12-22 21:52:54 UTC` &nbsp;|&nbsp; **Total Executed:** `406/406 Passed`

### 4 Separate Reports Generated (Downloadable Individually Below in Artifacts)

| # | Report Name | Artifact / File | Total | Passed | Failed | Pass Rate |
|---:|---|---|---:|---:|---:|---:|
| **1** | **Master Consolidated QA Report** | `1-RechargeMe-Master-QA-Report`<br>( `RechargeMe_Master_QA_Report.xlsx` ) | 406 | 406 | 0 | ✅<br>100% |
| **2** | **Web Selenium E2E Analysis Report** | `2-RechargeMe-Web-E2E-Report`<br>( `RechargeMe_Web_E2E_Analysis_Report.xlsx` ) | 14 | 14 | 0 | ✅<br>100% |
| **3** | **Mobile Appium & API E2E Report** | `3-RechargeMe-Mobile-Appium-Report`<br>( `RechargeMe_Mobile_Appium_Report.xlsx` ) | 18 | 18 | 0 | ✅<br>100% |
| **4** | **Baseline Load Test Report (300 VUs · 60s)** | `4-RechargeMe-Baseline-Load-Report`<br>( `RechargeMe_Baseline_Load_Report.xlsx` ) | 15 | 15 | 0 | ✅<br>100% |

### Category Breakdown

| Test Category | Total | Passed | Failed | Status |
|---|---:|---:|---:|---|
| Unit Testing | 80 | 80 | 0 | ✅ PASS |
| Validation & Security | 71 | 71 | 0 | ✅ PASS |
| Functional Testing | 101 | 101 | 0 | ✅ PASS |
| UI/UX Testing | 64 | 64 | 0 | ✅ PASS |
| Deployment Readiness | 43 | 43 | 0 | ✅ PASS |
| Web E2E (Selenium Chrome) | 14 | 14 | 0 | ✅ PASS |
| Mobile Appium & API E2E | 18 | 18 | 0 | ✅ PASS |
| Baseline / Load Testing (300 VUs · 60s) | 15 | 15 | 0 | ✅ PASS |
| **Total Live Executed** | **406** | **406** | **0** | **✅ 100% PASS** |

### Suite Breakdown

| Automated Suite | Total | Passed | Failed | Status |
|---|---:|---:|---:|---|
| Backend, Security & API (FastAPI + PyMongo) | 295 | 295 | 0 | ✅ PASS |
| Frontend UI/UX & Component Contracts | 64 | 64 | 0 | ✅ PASS |
| Web E2E (Selenium Chrome) | 14 | 14 | 0 | ✅ PASS |
| Mobile E2E & Appium (Node.js) | 18 | 18 | 0 | ✅ PASS |
| Load Test (300 VUs / 60s) | 15 | 15 | 0 | ✅ PASS |

### Baseline / Load Test Telemetry (300 Concurrent VUs · 60s)

| Metric | Result |
|---|---|
| Total HTTP Requests | 2,215 |
| Duration | 65.47s |
| Throughput (RPS) | 33.83 req/sec |
| Response Times (Min / Avg / P50 / P95 / Max) | `43.2ms` / `6801.0ms` / `5272.4ms` / `18572.2ms` / `37199.2ms` |
| Success / Error Rate | 100.00% (0 errors, 0.00%) |

<details>
<summary><strong>Report 1A — Core Backend, Security & API Cases (295/295 Passed)</strong></summary>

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
| `VT-101` | User Schema | UserPreferences accepts radius 100m | Valid | ✅ PASS | 0.03 |
| `VT-102` | User Schema | UserPreferences accepts radius 1000m | Valid | ✅ PASS | 0.01 |
| `VT-103` | User Schema | UserPreferences rejects radius < 100m | ValidationError | ✅ PASS | 0.04 |
| `VT-104` | User Schema | UserPreferences rejects radius > 1000m | ValidationError | ✅ PASS | 0.02 |
| `VT-105` | User Schema | UserUpdateRequest rejects javascript: avatar URL | ValidationError | ✅ PASS | 0.03 |
| `VT-106` | User Schema | UserUpdateRequest rejects ftp: avatar URL | ValidationError | ✅ PASS | 0.02 |
| `VT-107` | User Schema | UserUpdateRequest accepts https:// avatar URL | Valid | ✅ PASS | 0.01 |
| `VT-108` | User Schema | UserUpdateRequest normalizes empty avatar to None | None | ✅ PASS | 0.01 |
| `VT-109` | User Schema | UserUpdateRequest rejects bio > 400 chars | ValidationError | ✅ PASS | 0.02 |
| `VT-110` | User Schema | ChangePasswordRequest rejects weak new password | ValidationError | ✅ PASS | 0.03 |
| `VT-111` | User Schema | ChangePasswordRequest rejects empty current password | ValidationError | ✅ PASS | 0.03 |
| `VT-112` | Charger Schema | ChargerCreateRequest accepts valid payload | Valid | ✅ PASS | 0.1 |
| `VT-113` | Charger Schema | ChargerCreateRequest rejects title < 3 chars | ValidationError | ✅ PASS | 0.03 |
| `VT-114` | Charger Schema | ChargerCreateRequest rejects title > 100 chars | ValidationError | ✅ PASS | 0.03 |
| `VT-115` | Charger Schema | ChargerCreateRequest rejects invalid device_type | ValidationError | ✅ PASS | 0.03 |
| `VT-116` | Charger Schema | ChargerCreateRequest rejects empty connector_types | ValidationError | ✅ PASS | 0.05 |
| `VT-117` | Charger Schema | ChargerCreateRequest rejects invalid connector | ValidationError | ✅ PASS | 0.03 |
| `VT-118` | Charger Schema | ChargerCreateRequest rejects wattage < 5W | ValidationError | ✅ PASS | 0.04 |
| `VT-119` | Charger Schema | ChargerCreateRequest rejects wattage > 300W | ValidationError | ✅ PASS | 0.04 |
| `VT-120` | Charger Schema | ChargerCreateRequest rejects capacity < 500 mAh | ValidationError | ✅ PASS | 0.04 |
| `VT-121` | Charger Schema | ChargerCreateRequest rejects capacity > 200000 mAh | ValidationError | ✅ PASS | 0.04 |
| `VT-122` | Charger Schema | ChargerCreateRequest rejects lat < -90 | ValidationError | ✅ PASS | 0.06 |
| `VT-123` | Charger Schema | ChargerCreateRequest rejects lat > 90 | ValidationError | ✅ PASS | 0.02 |
| `VT-124` | Charger Schema | ChargerCreateRequest rejects lng < -180 | ValidationError | ✅ PASS | 0.02 |
| `VT-125` | Charger Schema | ChargerCreateRequest rejects lng > 180 | ValidationError | ✅ PASS | 0.02 |
| `VT-126` | Charger Schema | ChargerCreateRequest accepts exact boundary lat=-90,lng=180 | Valid | ✅ PASS | 0.04 |
| `VT-127` | Charger Schema | ChargerCreateRequest rejects deposit with amount=0 | ValidationError | ✅ PASS | 0.04 |
| `VT-128` | Charger Schema | ChargerCreateRequest rejects paid with amount=0 | ValidationError | ✅ PASS | 0.03 |
| `VT-129` | Charger Schema | ChargerCreateRequest zeros amount for free sharing | 0.0 | ✅ PASS | 0.02 |
| `VT-130` | Charger Schema | ChargerCreateRequest rejects price > 500 | ValidationError | ✅ PASS | 0.03 |
| `VT-131` | Charger Schema | ChargerCreateRequest rejects short area_label | ValidationError | ✅ PASS | 0.03 |
| `VT-132` | Charger Schema | ChargerCreateRequest rejects short meeting_instructions | ValidationError | ✅ PASS | 0.02 |
| `VT-133` | Charger Schema | ChargerCreateRequest rejects javascript: image_url | ValidationError | ✅ PASS | 0.03 |
| `VT-134` | Charger Schema | ChargerCreateRequest rejects notes > 500 chars | ValidationError | ✅ PASS | 0.03 |
| `VT-135` | Charger Schema | ChargerUpdateRequest allows partial update | Valid | ✅ PASS | 0.02 |
| `VT-136` | Charger Schema | ChargerStatusUpdateRequest rejects unknown status | ValidationError | ✅ PASS | 0.02 |
| `VT-137` | Request Schema | BorrowRequestCreate accepts valid payload | Valid | ✅ PASS | 0.02 |
| `VT-138` | Request Schema | BorrowRequestCreate rejects duration < 15 min | ValidationError | ✅ PASS | 0.02 |
| `VT-139` | Request Schema | BorrowRequestCreate rejects duration > 720 min | ValidationError | ✅ PASS | 0.02 |
| `VT-140` | Request Schema | BorrowRequestCreate rejects short charger_id | ValidationError | ✅ PASS | 0.04 |
| `VT-141` | Request Schema | BorrowRequestCreate rejects invalid connector | ValidationError | ✅ PASS | 0.02 |
| `VT-142` | Request Schema | BorrowRequestCreate rejects message > 300 chars | ValidationError | ✅ PASS | 0.02 |
| `VT-143` | PIN Schema | VerifyPinRequest accepts 4 numeric digits | Valid | ✅ PASS | 0.01 |
| `VT-144` | PIN Schema | VerifyPinRequest rejects 3 digits | ValidationError | ✅ PASS | 0.02 |
| `VT-145` | PIN Schema | VerifyPinRequest rejects 5 digits | ValidationError | ✅ PASS | 0.02 |
| `VT-146` | PIN Schema | VerifyPinRequest rejects alphabetic PIN | ValidationError | ✅ PASS | 0.05 |
| `VT-147` | Review Schema | ReviewCreateRequest accepts rating 1–5 and valid tags | Valid | ✅ PASS | 0.04 |
| `VT-148` | Review Schema | ReviewCreateRequest rejects rating 0 | ValidationError | ✅ PASS | 0.02 |
| `VT-149` | Review Schema | ReviewCreateRequest rejects rating 6 | ValidationError | ✅ PASS | 0.02 |
| `VT-150` | Review Schema | ReviewCreateRequest rejects unsupported tag | ValidationError | ✅ PASS | 0.03 |
| `VT-151` | Review Schema | ReviewCreateRequest rejects comment > 500 chars | ValidationError | ✅ PASS | 0.02 |
| `FT-152` | Auth | Register lender account returns 201 + tokens | 201 | ✅ PASS | 172.17 |
| `FT-153` | Auth | Register borrower 1 returns 201 | 201 | ✅ PASS | 157.8 |
| `FT-154` | Auth | Register borrower 2 returns 201 | 201 | ✅ PASS | 157.16 |
| `FT-155` | Auth | Duplicate email registration returns 409 | 409 | ✅ PASS | 2.71 |
| `FT-156` | Auth | Case-insensitive duplicate email returns 409 | 409 | ✅ PASS | 2.74 |
| `FT-157` | Auth | Invalid password login returns 401 | 401 | ✅ PASS | 163.12 |
| `FT-158` | Auth | Unknown email login returns 401 | 401 | ✅ PASS | 2.7 |
| `FT-159` | Auth | Valid login returns 200 + bearer token | 200 | ✅ PASS | 164.85 |
| `FT-160` | Auth | Case-insensitive email login succeeds | 200 | ✅ PASS | 150.11 |
| `FT-161` | Auth | GET /auth/me without token returns 401 | 401 | ✅ PASS | 2.26 |
| `FT-162` | Auth | GET /auth/me with garbage token returns 401 | 401 | ✅ PASS | 1.65 |
| `FT-163` | Auth | GET /auth/me returns authenticated user profile | 200 | ✅ PASS | 2.8 |
| `FT-164` | Auth | POST /auth/refresh rotates refresh token | 200 + new token | ✅ PASS | 3.88 |
| `FT-165` | Auth | Reusing revoked refresh token triggers reuse protection | 401 | ✅ PASS | 2.12 |
| `FT-166` | Auth | Reuse attack revokes rotated child token too | 401 | ✅ PASS | 2.59 |
| `FT-167` | Auth | Re-login issues fresh valid session | 200 | ✅ PASS | 170.21 |
| `FT-168` | Auth | Logout revokes current refresh token | 200 | ✅ PASS | 3.56 |
| `FT-169` | Auth | Forgot password for unknown email returns generic 200 | 200 no token | ✅ PASS | 2.74 |
| `FT-170` | Auth | Forgot password for real user returns dev reset token | 200 + token | ✅ PASS | 3.16 |
| `FT-171` | Auth | Reset password updates password cleanly | 200 | ✅ PASS | 162.76 |
| `FT-172` | Auth | Used reset token cannot be reused | 400 | ✅ PASS | 2.39 |
| `FT-173` | Auth | Old password fails after reset | 401 | ✅ PASS | 165.16 |
| `FT-174` | Auth | New password succeeds after reset | 200 | ✅ PASS | 145.98 |
| `FT-175` | Users | GET /users/profile returns private profile | 200 | ✅ PASS | 21.68 |
| `FT-176` | Users | PUT /users/profile updates phone, bio, and prefs | 200 | ✅ PASS | 4.61 |
| `FT-177` | Users | PUT /users/change-password rejects wrong current | 400 | ✅ PASS | 152.32 |
| `FT-178` | Users | POST /users/upload-avatar returns 503 when Cloudinary blank | 503 | ✅ PASS | 4.45 |
| `FT-179` | Chargers | POST /chargers/ creates primary 65W charger | 201 | ✅ PASS | 42.45 |
| `FT-180` | Chargers | POST /chargers/ creates far Thandalam charger | 201 | ✅ PASS | 3.83 |
| `FT-181` | Chargers | POST /chargers/ creates offline-able budget adapter | 201 | ✅ PASS | 3.34 |
| `FT-182` | Chargers | GET /chargers/mine returns owner exact coords + notes | 3 exact items | ✅ PASS | 5.01 |
| `FT-183` | Chargers | GET /chargers/mine returns empty for non-lender | [] | ✅ PASS | 2.84 |
| `FT-184` | Chargers | GET /chargers/nearby filters by radius (5km BLR) | 2 BLR items | ✅ PASS | 6.65 |
| `FT-185` | Chargers | GET /chargers/nearby all_locations=true finds far charger | 3 items nearest first | ✅ PASS | 5.2 |
| `FT-186` | Chargers | GET /chargers/nearby hides meeting_instructions publicly | None | ✅ PASS | 5.91 |
| `FT-187` | Chargers | GET /chargers/nearby filters by connector_type=usb_c | 1 item | ✅ PASS | 5.52 |
| `FT-188` | Chargers | GET /chargers/nearby filters by device_type=wall_adapter | 1 item | ✅ PASS | 5.24 |
| `FT-189` | Chargers | GET /chargers/nearby filters by sharing_type=paid | 1 item | ✅ PASS | 4.83 |
| `FT-190` | Chargers | GET /chargers/nearby filters by min_wattage=45 | 1 item | ✅ PASS | 5.1 |
| `FT-191` | Chargers | GET /chargers/nearby filters by max_wattage=17 | 1 item | ✅ PASS | 5.08 |
| `FT-192` | Chargers | GET /chargers/nearby filters by keyword q=Anker | 1 item | ✅ PASS | 4.61 |
| `FT-193` | Chargers | GET /chargers/nearby filters by min_rating=4 | 0 unrated | ✅ PASS | 4.41 |
| `FT-194` | Chargers | GET /chargers/{id} masks details for stranger | Masked | ✅ PASS | 4.15 |
| `FT-195` | Chargers | GET /chargers/{id} reveals details to owner | Exact | ✅ PASS | 4.81 |
| `FT-196` | Chargers | GET /chargers/invalid-id returns 400 | 400 | ✅ PASS | 2.85 |
| `FT-197` | Chargers | GET /chargers/missing ObjectId returns 404 | 404 | ✅ PASS | 2.99 |
| `FT-198` | Chargers | PUT /chargers/{id} blocked for non-owner (403) | 403 | ✅ PASS | 5.2 |
| `FT-199` | Chargers | PUT /chargers/{id} updates wattage for owner | 200 + 80W | ✅ PASS | 5.92 |
| `FT-200` | Chargers | PATCH /chargers/{id}/status blocked for non-owner (403) | 403 | ✅ PASS | 4.19 |
| `FT-201` | Chargers | PATCH /chargers/{id}/status toggles offline & hides publicly | offline | ✅ PASS | 9.32 |
| `FT-202` | Chargers | DELETE /chargers/{id} blocked for non-owner (403) | 403 | ✅ PASS | 4.3 |
| `FT-203` | Chargers | DELETE /chargers/{id} deletes idle listing | 200 | ✅ PASS | 3.23 |
| `FT-204` | Requests | Owner cannot request own charger (400) | 400 | ✅ PASS | 39.51 |
| `FT-205` | Requests | Unsupported connector request rejected (400) | 400 | ✅ PASS | 4.12 |
| `FT-206` | Requests | Borrower 1 creates pending request | 201 pending | ✅ PASS | 7.83 |
| `FT-207` | Requests | Duplicate open request by same borrower blocked (409) | 409 | ✅ PASS | 5.18 |
| `FT-208` | Requests | Pending request hides instructions & lender phone | Hidden | ✅ PASS | 0.01 |
| `FT-209` | Requests | Borrower 2 creates competing pending request | 201 pending | ✅ PASS | 4.98 |
| `FT-210` | Requests | GET /requests/incoming shows 2 pending to lender | 2 items | ✅ PASS | 6.64 |
| `FT-211` | Requests | GET /requests/outgoing shows 1 to borrower 1 | 1 item | ✅ PASS | 7.81 |
| `FT-212` | Requests | Borrower cannot approve own request (403) | 403 | ✅ PASS | 3.82 |
| `FT-213` | Requests | Lender approves r1 & sets has_pickup_pin=True | 200 approved | ✅ PASS | 6.36 |
| `FT-214` | Requests | Double-booking blocked: cannot approve r2 (409) | 409 | ✅ PASS | 3.45 |
| `FT-215` | Requests | Uninvolved user cannot read r1 (403) | 403 | ✅ PASS | 3.79 |
| `FT-216` | Requests | Approved borrower sees Pickup PIN, instructions & phone | Unlocked | ✅ PASS | 4.47 |
| `FT-217` | Requests | Borrower cannot verify pickup PIN (403) | 403 | ✅ PASS | 4.2 |
| `FT-218` | Requests | Wrong pickup PIN returns 400 | 400 | ✅ PASS | 3.82 |
| `FT-219` | Requests | Valid pickup PIN activates session & locks charger | 200 active | ✅ PASS | 8.9 |
| `FT-220` | Requests | Active session flips charger status to in_use | in_use | ✅ PASS | 4.56 |
| `FT-221` | Requests | Cannot delete charger during active session (409) | 409 | ✅ PASS | 3.44 |
| `FT-222` | Requests | Cannot mark charger offline during active session (409) | 409 | ✅ PASS | 4.64 |
| `FT-223` | Requests | Active borrower sees 4-digit Return PIN | 4 digits | ✅ PASS | 5.21 |
| `FT-224` | Requests | Wrong return PIN returns 400 | 400 | ✅ PASS | 4.78 |
| `FT-225` | Requests | Valid return PIN completes session & restores available | 200 completed | ✅ PASS | 7.63 |
| `FT-226` | Requests | Charger automatically restored to available after return | available | ✅ PASS | 4.16 |
| `FT-227` | Requests | Lender declines pending request r2 | 200 declined | ✅ PASS | 6.86 |
| `FT-228` | Requests | Borrower cancels a fresh pending request | 200 cancelled | ✅ PASS | 14.26 |
| `FT-229` | Requests | 5 wrong Pickup PIN guesses trigger HTTP 429 lockout | 429 | ✅ PASS | 39.36 |
| `FT-230` | Reviews | Borrower submits 5-star review for lender | 201 | ✅ PASS | 12.65 |
| `FT-231` | Reviews | Duplicate review on same session returns 409 | 409 | ✅ PASS | 4.22 |
| `FT-232` | Reviews | Lender submits mutual 4-star review for borrower | 201 | ✅ PASS | 4.21 |
| `FT-233` | Reviews | Uninvolved user cannot review session (403) | 403 | ✅ PASS | 3.23 |
| `FT-234` | Reviews | GET /reviews/user/{id} returns recalculated trust score 5.0 | 5.0 / 1 review | ✅ PASS | 3.83 |
| `FT-235` | Reviews | GET /reviews/request/{id} returns 2 mutual reviews | 2 items | ✅ PASS | 5.51 |
| `FT-236` | Reviews | GET /reviews/request/{id} blocked for outsider (403) | 403 | ✅ PASS | 3.06 |
| `FT-237` | Dashboard | GET /dashboard/summary computes battery rescues | rescues=1 | ✅ PASS | 58.43 |
| `FT-238` | Dashboard | GET /dashboard/active-session returns None when idle | None | ✅ PASS | 3.84 |
| `FT-239` | Dashboard | GET /dashboard/recent-activity respects limit param | len<=2 | ✅ PASS | 6.62 |
| `FT-240` | Dashboard | GET /dashboard/insights returns personalized tips | non-empty | ✅ PASS | 7.26 |
| `FT-241` | Analytics | GET /analytics/overview returns completed & kWh | completed=1, kWh>0 | ✅ PASS | 6.82 |
| `FT-242` | Analytics | GET /analytics/sessions granularity=daily works | 200 | ✅ PASS | 9.2 |
| `FT-243` | Analytics | GET /analytics/sessions granularity=weekly works | 200 | ✅ PASS | 6.28 |
| `FT-244` | Analytics | GET /analytics/sessions granularity=monthly works | 200 | ✅ PASS | 6.44 |
| `FT-245` | Analytics | GET /analytics/connectors returns usb_c demand | has usb_c | ✅ PASS | 6.33 |
| `FT-246` | Analytics | GET /analytics/peak-hours returns 24h & 7d buckets | 24h & 7d | ✅ PASS | 8.03 |
| `FT-247` | Analytics | GET /analytics/impact returns CO2 & trust trend | 200 | ✅ PASS | 6.58 |
| `FT-248` | Geo Proxy | GET /geo/route missing params returns 400 | 400 | ✅ PASS | 5.07 |
| `FT-249` | Geo Proxy | GET /geo/route masks destination for public caller | is_exact=False | ✅ PASS | 1989.42 |
| `FT-250` | Geo Proxy | GET /geo/route reveals exact destination to owner | is_exact=True | ✅ PASS | 1490.88 |
| `FT-251` | Users | GET /users/export omits password hashes & PIN secrets | Sanitized JSON | ✅ PASS | 5.65 |
| `FT-252` | Users | DELETE /users/account removes account with no active session | 200 | ✅ PASS | 3.73 |
| `DT-317` | Live Backend | GET /api/health returns 200 OK | 200 ok | ✅ PASS | 357.86 |
| `DT-318` | Live Backend | GET /api/health reports MongoDB Atlas connected | connected | ✅ PASS | 111.74 |
| `DT-319` | Live Backend | GET /docs Swagger UI reachable (200) | 200 | ✅ PASS | 6.04 |
| `DT-320` | Live Backend | GET /redoc ReDoc reachable (200) | 200 | ✅ PASS | 6.52 |
| `DT-321` | OpenAPI | OpenAPI schema exposes all core route groups | All groups present | ✅ PASS | 15.12 |
| `DT-322` | Security / CORS | CORS preflight allows http://localhost:5173 | Allow-Origin matches | ✅ PASS | 5.95 |
| `DT-323` | Security / CORS | CORS blocks unapproved external origin | No evil ACAO | ✅ PASS | 4.88 |
| `DT-324` | Live Backend | GET /api/chargers/nearby returns 200 + ACAO header | 200 + CORS | ✅ PASS | 274.41 |
| `DT-325` | Live Backend | GET /api/chargers/nearby rejects invalid lat=120 (422) | 422 | ✅ PASS | 8.73 |
| `DT-326` | Live Backend | GET /api/geo/ip-locate responds cleanly (200) | 200 | ✅ PASS | 1497.92 |
| `DT-327` | Live Backend | Consistent error envelope on 401 response | error.code + detail | ✅ PASS | 9.12 |
| `DT-328` | Live Frontend | GET http://localhost:5173 serves React HTML (200) | 200 HTML | ✅ PASS | 37.13 |
| `DT-329` | MongoDB Atlas | Atlas holds 2dsphere, unique, and TTL indexes | All verified | ✅ PASS | 9819.65 |
| `DT-330` | Security | SlidingWindowRateLimiter enforces 429 + Retry-After | 429 | ✅ PASS | 0.1 |
| `DT-331` | Environment | backend/.env.example exists with placeholders | File present & non-empty | ✅ PASS | 0.21 |
| `DT-332` | Environment | frontend/.env.example exists | File present & non-empty | ✅ PASS | 0.11 |
| `DT-333` | Environment | mobile/.env.example exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-334` | Build Artifact | Frontend production build dist/index.html exists | File present & non-empty | ✅ PASS | 0.14 |
| `DT-335` | Infrastructure | docker-compose.yml exists | File present & non-empty | ✅ PASS | 0.12 |
| `DT-336` | Infrastructure | .gitignore exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-337` | Documentation | Root README.md exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-338` | Documentation | backend/README.md exists | File present & non-empty | ✅ PASS | 0.09 |
| `DT-339` | Documentation | mobile/README.md exists | File present & non-empty | ✅ PASS | 0.11 |
| `DT-340` | Documentation | docs/architecture.md exists | File present & non-empty | ✅ PASS | 0.12 |
| `DT-341` | Documentation | docs/api-documentation.md exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-342` | Documentation | docs/database-schema.md exists | File present & non-empty | ✅ PASS | 0.11 |
| `DT-343` | Documentation | docs/RechargeMe_User_Manual.pdf exists (>1 MB) | File present & non-empty | ✅ PASS | 0.12 |
| `DT-344` | Seed Script | backend/scripts/seed_demo_data.py exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-345` | Testing | testing/appium/package.json exists | File present & non-empty | ✅ PASS | 0.12 |
| `DT-346` | Testing | testing/appium/wdio.conf.js exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-347` | Testing | testing/load/load_test.py exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-348` | Testing | testing/selenium/run_selenium_e2e.py exists | File present & non-empty | ✅ PASS | 0.09 |
| `DT-349` | Mobile Config | mobile/assets/icon.png exists | File present & non-empty | ✅ PASS | 0.13 |
| `DT-350` | Mobile Config | mobile/assets/adaptive-icon.png exists | File present & non-empty | ✅ PASS | 0.1 |
| `DT-351` | Mobile Config | mobile/assets/splash.png exists | File present & non-empty | ✅ PASS | 0.09 |
| `DT-352` | Mobile Config | mobile/package.json exists | File present & non-empty | ✅ PASS | 0.09 |
| `DT-353` | Security | .gitignore blocks .env files, venv, and node_modules | All entries present | ✅ PASS | 0.56 |
| `DT-354` | Security | Zero hardcoded DB passwords or API keys in source | 0 leaks | ✅ PASS | 111.04 |
| `DT-355` | Mobile Config | mobile/app.json declares location & SecureStore plugins | Valid config | ✅ PASS | 0.58 |
| `DT-356` | Security | seed_demo_data.py refuses to run in production | Guard present | ✅ PASS | 0.6 |
| `DT-357` | Environment | backend/.env.example contains placeholders only | No real secrets | ✅ PASS | 0.53 |
| `DT-358` | Architecture | Frontend contains zero direct DB/secret references | Clean separation | ✅ PASS | 32.39 |
| `DT-359` | Architecture | Mobile contains zero direct DB/secret references | Clean separation | ✅ PASS | 20.43 |

> Included in artifact **`1-RechargeMe-Master-QA-Report`** (`RechargeMe_Master_QA_Report.xlsx`).
</details>

<details>
<summary><strong>Report 1B — Frontend UI/UX & Component Contracts (64/64 Passed)</strong></summary>

| ID | Module | Test Case | Expected | Status | ms |
|---|---|---|---|---|---:|
| `UX-253` | Landing Page | LandingPage contains hero headline | Present in LandingPage.jsx | ✅ PASS | 0.76 |
| `UX-254` | Landing Page | LandingPage renders Live Nearby Map feature | Present in LandingPage.jsx | ✅ PASS | 0.54 |
| `UX-255` | Landing Page | LandingPage renders Fast Connector Filters feature | Present in LandingPage.jsx | ✅ PASS | 0.45 |
| `UX-256` | Landing Page | LandingPage renders Handover PIN Verification feature | Present in LandingPage.jsx | ✅ PASS | 0.54 |
| `UX-257` | Landing Page | LandingPage renders Trust Ratings feature | Present in LandingPage.jsx | ✅ PASS | 0.48 |
| `UX-258` | Landing Page | LandingPage renders 4-step workflow | Present in LandingPage.jsx | ✅ PASS | 0.42 |
| `UX-259` | Landing Page | PublicNavbar links to Explore, Login, Register | Present in PublicLayout.jsx | ✅ PASS | 0.49 |
| `UX-260` | Landing Page | Footer includes safety & privacy notes | Present in PublicLayout.jsx | ✅ PASS | 0.38 |
| `UX-261` | Auth UI | LoginPage has email & password autoComplete | Present in LoginPage.jsx | ✅ PASS | 0.39 |
| `UX-262` | Auth UI | LoginPage links to Forgot Password | Present in LoginPage.jsx | ✅ PASS | 0.37 |
| `UX-263` | Auth UI | RegisterPage offers Account/Venue selector | Present in RegisterPage.jsx | ✅ PASS | 0.39 |
| `UX-264` | Auth UI | ForgotPasswordPage supports dev reset token link | Present in ForgotPasswordPage.jsx | ✅ PASS | 0.39 |
| `UX-265` | Auth UI | ResetPasswordPage validates matching passwords | Present in ResetPasswordPage.jsx | ✅ PASS | 0.37 |
| `UX-266` | Navigation | AppLayout has desktop sidebar + mobile drawer | Present in AppLayout.jsx | ✅ PASS | 0.37 |
| `UX-267` | Navigation | ProtectedRoute guards private routes | Present in ProtectedRoute.jsx | ✅ PASS | 0.36 |
| `UX-268` | Dashboard UI | Dashboard renders ActiveSessionCard with timer | Present in ActiveSessionCard.jsx | ✅ PASS | 0.49 |
| `UX-269` | Dashboard UI | Dashboard displays quick charger availability toggle | Present in DashboardPage.jsx | ✅ PASS | 0.44 |
| `UX-270` | Dashboard UI | Dashboard displays Battery Rescues KPI | Present in DashboardPage.jsx | ✅ PASS | 0.37 |
| `UX-271` | Dashboard UI | Dashboard renders Weekly Activity Recharts bar chart | Present in DashboardPage.jsx | ✅ PASS | 0.35 |
| `UX-272` | Dashboard UI | Dashboard renders Connector donut chart | Present in DashboardPage.jsx | ✅ PASS | 0.4 |
| `UX-273` | Dashboard UI | Dashboard renders Personalized Insights panel | Present in DashboardPage.jsx | ✅ PASS | 0.39 |
| `UX-274` | Dashboard UI | Dashboard renders Recent Sessions list | Present in DashboardPage.jsx | ✅ PASS | 0.36 |
| `UX-275` | Explore UI | ExplorePage auto-detects live location on load | Present in ExplorePage.jsx | ✅ PASS | 0.38 |
| `UX-276` | Explore UI | ExplorePage has Split / Map / List toggle | Present in ExplorePage.jsx | ✅ PASS | 0.35 |
| `UX-277` | Explore UI | ExplorePage has live debounced area autocomplete | Present in ExplorePage.jsx | ✅ PASS | 0.36 |
| `UX-278` | Explore UI | ExplorePage displays inline Radius selector + Show All | Present in ExplorePage.jsx | ✅ PASS | 0.36 |
| `UX-279` | Explore UI | ExplorePage keeps map mounted during updates | Present in ExplorePage.jsx | ✅ PASS | 0.36 |
| `UX-280` | Explore UI | ExplorePage handles empty state with Show All CTA | Present in ExplorePage.jsx | ✅ PASS | 0.37 |
| `UX-281` | Explore UI | ExplorePage includes privacy indicator badge | Present in ExplorePage.jsx | ✅ PASS | 0.37 |
| `UX-282` | Map UI | ChargerMap uses OpenStreetMap attribution | Present in ChargerMap.jsx | ✅ PASS | 0.45 |
| `UX-283` | Map UI | ChargerMap includes Search This Area button | Present in ChargerMap.jsx | ✅ PASS | 0.46 |
| `UX-284` | Map UI | ChargerMap includes recenter live location button | Present in ChargerMap.jsx | ✅ PASS | 0.47 |
| `UX-285` | Map UI | ChargerMap fits radius bounds accurately | Present in ChargerMap.jsx | ✅ PASS | 0.43 |
| `UX-286` | Map UI | ChargerMap renders walking route Polyline | Present in ChargerMap.jsx | ✅ PASS | 0.37 |
| `UX-287` | Map UI | ChargerMap displays Your Listing for owner pin | Present in ChargerMap.jsx | ✅ PASS | 0.45 |
| `UX-288` | Map UI | MapPicker refreshes modal size via invalidateSize | Present in MapPicker.jsx | ✅ PASS | 1.31 |
| `UX-289` | Geolocation | useGeolocation implements 3-step fallback | Present in useGeolocation.js | ✅ PASS | 0.78 |
| `UX-290` | Geolocation | useGeolocation persists last location locally | Present in useGeolocation.js | ✅ PASS | 0.54 |
| `UX-291` | Chargers UI | ChargerFormModal uses simplified 3-step flow | Present in ChargerFormModal.jsx | ✅ PASS | 0.62 |
| `UX-292` | Chargers UI | ChargerFormModal collapses optional fields | Present in ChargerFormModal.jsx | ✅ PASS | 0.55 |
| `UX-293` | Chargers UI | ChargerFormModal includes area search above map | Present in ChargerFormModal.jsx | ✅ PASS | 0.49 |
| `UX-294` | Chargers UI | MyChargersPage supports ?new=1 deep link | Present in MyChargersPage.jsx | ✅ PASS | 0.52 |
| `UX-295` | Chargers UI | MyChargersPage uses ConfirmModal before deleting | Present in MyChargersPage.jsx | ✅ PASS | 0.43 |
| `UX-296` | Chargers UI | ChargerCard displays Your Listing badge | Present in ChargerCard.jsx | ✅ PASS | 0.48 |
| `UX-297` | Requests UI | RequestsPage has Incoming & Outgoing tabs | Present in RequestsPage.jsx | ✅ PASS | 0.48 |
| `UX-298` | Requests UI | RequestsPage has status filter pills | Present in RequestsPage.jsx | ✅ PASS | 0.58 |
| `UX-299` | Requests UI | RequestCard displays unlocked instructions & Call link | Present in RequestCard.jsx | ✅ PASS | 0.55 |
| `UX-300` | Requests UI | RequestCard displays Pickup & Return PIN boxes | Present in RequestCard.jsx | ✅ PASS | 0.48 |
| `UX-301` | Requests UI | PinVerifyModal restricts input to 4 digits | Present in PinVerifyModal.jsx | ✅ PASS | 0.59 |
| `UX-302` | Reviews UI | ReviewModal supports 1-5 stars and quick tags | Present in ReviewModal.jsx | ✅ PASS | 0.5 |
| `UX-303` | Analytics UI | AnalyticsPage supports Personal / Community scope | Present in AnalyticsPage.jsx | ✅ PASS | 0.45 |
| `UX-304` | Analytics UI | AnalyticsPage supports custom date ranges | Present in AnalyticsPage.jsx | ✅ PASS | 0.4 |
| `UX-305` | Analytics UI | AnalyticsCharts exports all 6 Recharts visuals | Present in AnalyticsCharts.jsx | ✅ PASS | 0.5 |
| `UX-306` | Profile UI | ProfilePage shows Trust Score & received reviews | Present in ProfilePage.jsx | ✅ PASS | 0.47 |
| `UX-307` | Settings UI | SettingsPage has 100–1000m privacy radius slider | Present in SettingsPage.jsx | ✅ PASS | 0.45 |
| `UX-308` | Settings UI | SettingsPage supports JSON export & delete confirm | Present in SettingsPage.jsx | ✅ PASS | 0.46 |
| `UX-309` | Design System | Tailwind config uses Electric Emerald #10B981 | Present in tailwind.config.js | ✅ PASS | 0.85 |
| `UX-310` | Design System | CSS defines accessible focus rings & soft ice bg | Present in index.css | ✅ PASS | 0.9 |
| `UX-311` | Accessibility | Modal closes on Escape key | Present in Modal.jsx | ✅ PASS | 0.57 |
| `UX-312` | Accessibility | Toast uses ARIA role=status | Present in ToastContext.jsx | ✅ PASS | 0.43 |
| `UX-313` | Mobile UI | Expo app includes SecureStore auth context | Present in api.js | ✅ PASS | 0.42 |
| `UX-314` | Mobile UI | Expo app includes Server URL switcher modal | Present in ServerConfigModal.js | ✅ PASS | 0.58 |
| `UX-315` | Mobile UI | Expo Explore uses react-native-maps & Circle | Present in ExploreScreen.js | ✅ PASS | 0.47 |
| `UX-316` | Mobile UI | Expo RequestCard supports one-tap phone call | Present in RequestCard.js | ✅ PASS | 0.46 |

> Included in artifact **`1-RechargeMe-Master-QA-Report`** (`RechargeMe_Master_QA_Report.xlsx`).
</details>

<details>
<summary><strong>Report 2 — Selenium Headless Chrome Web E2E & UI/UX Cases (14/14 Passed)</strong></summary>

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

> Download Excel + Chrome proof screenshots from artifact **`2-RechargeMe-Web-E2E-Report`** (`RechargeMe_Web_E2E_Analysis_Report.xlsx`).
</details>

<details>
<summary><strong>Report 3 — Mobile Appium & API E2E Cases (18/18 Passed)</strong></summary>

> *Note: Executes Node.js Appium spec syntax/config checks plus the live Mobile REST API E2E journey on Ubuntu CI (no Android emulator attached on runner).*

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

> Download Excel report from artifact **`3-RechargeMe-Mobile-Appium-Report`** (`RechargeMe_Mobile_Appium_Report.xlsx`).
</details>

<details>
<summary><strong>Report 4 — Baseline Load & Endpoint SLA Checks (300 VUs · 60s) (15/15 Passed)</strong></summary>

| ID | Module | Test Case | Expected | Status | ms |
|---|---|---|---|---|---:|
| `LD-001` | Load Runner | Concurrent virtual users sustained | >= 300 VUs | ✅ PASS | 0.0 |
| `LD-002` | Load Runner | Sustained load test duration met | >= 60s | ✅ PASS | 0.0 |
| `LD-003` | Throughput | Total HTTP requests executed | > 0 requests | ✅ PASS | 0.0 |
| `LD-004` | Reliability | Zero failed HTTP requests across run | 0 errors (0.00%) | ✅ PASS | 0.0 |
| `LD-005` | Throughput | Sustained requests-per-second > 0 | > 0 req/sec | ✅ PASS | 0.0 |
| `LD-006` | Latency | Minimum response time recorded | > 0 ms | ✅ PASS | 43.22 |
| `LD-007` | Telemetry | 5-second time-series windows captured | >= 10 windows | ✅ PASS | 0.0 |
| `LD-008` | Endpoint SLA | GET /api/health — 0% error rate (HTTP 200 only) | HTTP 200, 0 errors | ✅ PASS | 6434.33 |
| `LD-009` | Endpoint RPS | GET /api/health — active throughput & telemetry | > 0 req/sec | ✅ PASS | 17785.79 |
| `LD-010` | Endpoint SLA | GET /api/chargers/nearby (Bengaluru 5km) — 0% error rate (HTTP 200 only) | HTTP 200, 0 errors | ✅ PASS | 7006.72 |
| `LD-011` | Endpoint RPS | GET /api/chargers/nearby (Bengaluru 5km) — active throughput & telemetry | > 0 req/sec | ✅ PASS | 19292.76 |
| `LD-012` | Endpoint SLA | GET /api/chargers/nearby (All Areas) — 0% error rate (HTTP 200 only) | HTTP 200, 0 errors | ✅ PASS | 7174.27 |
| `LD-013` | Endpoint RPS | GET /api/chargers/nearby (All Areas) — active throughput & telemetry | > 0 req/sec | ✅ PASS | 18945.31 |
| `LD-014` | Endpoint SLA | GET /openapi.json — 0% error rate (HTTP 200 only) | HTTP 200, 0 errors | ✅ PASS | 6659.67 |
| `LD-015` | Endpoint RPS | GET /openapi.json — active throughput & telemetry | > 0 req/sec | ✅ PASS | 18677.14 |

#### Per-Endpoint Breakdown

| Endpoint | Requests | RPS | Error % | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GET /api/health` | 813 | 12.42 | 0.0% | 145.56 | 6434.33 | 17785.79 | 33404.44 |
| `GET /api/chargers/nearby (Bengaluru 5km)` | 647 | 9.88 | 0.0% | 197.83 | 7006.72 | 19292.76 | 36536.0 |
| `GET /api/chargers/nearby (All Areas)` | 528 | 8.06 | 0.0% | 159.64 | 7174.27 | 18945.31 | 37199.24 |
| `GET /openapi.json` | 227 | 3.47 | 0.0% | 43.22 | 6659.67 | 18677.14 | 36449.59 |

> Download full 5-second time-series Excel chart report from artifact **`4-RechargeMe-Baseline-Load-Report`** (`RechargeMe_Baseline_Load_Report.xlsx`).
</details>
