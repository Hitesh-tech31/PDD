# RechargeMe MongoDB Atlas Schema

Database name: `recharge_me_db` (configurable via `DATABASE_NAME`).

## Collections

### `users`
- `_id`: ObjectId
- `name`: string
- `email`: string (unique, lowercase)
- `hashed_password`: string (Argon2id)
- `phone`: string | null
- `bio`: string | null
- `default_area`: string | null
- `profile_image`: string | null
- `is_lender`: boolean
- `venue_type`: `"individual" | "cafe" | "library" | "shop" | "campus"`
- `trust_score`: float (0.0–5.0, recalculated from `reviews`)
- `total_reviews`: int
- `preferences`: object (`email_notifications`, `in_app_notifications`, `request_alerts`, `return_reminders`, `privacy_radius_meters`, `show_phone_after_approval`)
- `created_at`, `updated_at`: UTC datetime

**Indexes**: `uq_users_email` (`email` unique)

### `chargers`
- `_id`: ObjectId
- `owner_id`: ObjectId (ref `users._id`)
- `title`: string
- `device_type`: `"power_bank" | "wall_adapter" | "laptop_charger" | "wireless_magsafe" | "venue_station"`
- `connector_types`: string[] (`usb_c`, `lightning`, `micro_usb`, `usb_a`, `wireless_qi`, `laptop_usb_c_pd`)
- `capacity_mah`: int | null
- `wattage`: int
- `cable_included`: boolean
- `sharing_type`: `"free" | "deposit" | "paid"`
- `price_amount`: float
- `status`: `"available" | "in_use" | "offline"`
- `available_hours`: string
- `location`: `{ "type": "Point", "coordinates": [longitude, latitude] }` (GeoJSON WGS84)
- `area_label`: string (public neighborhood/landmark)
- `meeting_instructions`: string (private until request approved/active)
- `image_url`: string | null
- `notes`: string
- `created_at`, `updated_at`: UTC datetime

**Indexes**:
- `geo_chargers_location` (`location: "2dsphere"`)
- `idx_chargers_owner_status` (`owner_id`, `status`)
- `idx_chargers_status`, `idx_chargers_device_type`, `idx_chargers_connectors`, `idx_chargers_wattage`, `idx_chargers_sharing_type`

### `borrow_requests`
- `_id`: ObjectId
- `charger_id`: ObjectId (ref `chargers._id`)
- `borrower_id`: ObjectId (ref `users._id`)
- `lender_id`: ObjectId (ref `users._id`)
- `status`: `"pending" | "approved" | "active" | "completed" | "declined" | "cancelled"`
- `requested_duration_minutes`: int
- `needed_connector`: string
- `message`: string | null
- `pickup_pin_hash`, `pickup_pin_enc`: string | null (active only while `approved`, cleared after pickup)
- `return_pin_hash`, `return_pin_enc`: string | null (active only while `active`, cleared after return)
- `pickup_attempts`, `return_attempts`: int (capped at 5)
- `approved_at`, `started_at`, `completed_at`, `declined_at`, `cancelled_at`: UTC datetime | null
- `created_at`, `updated_at`: UTC datetime

**Indexes**: `borrower_id`, `lender_id`, `charger_id`, `status`, `(charger_id, status)`, `(borrower_id, created_at desc)`, `(lender_id, created_at desc)`

### `reviews`
- `_id`: ObjectId
- `request_id`: ObjectId (ref `borrow_requests._id`)
- `reviewer_id`: ObjectId (ref `users._id`)
- `reviewee_id`: ObjectId (ref `users._id`)
- `rating`: int (1–5)
- `tags`: string[]
- `comment`: string | null
- `created_at`: UTC datetime

**Indexes**: `idx_reviews_reviewee`, `uq_reviews_request_reviewer` (`request_id`, `reviewer_id` unique)

### `refresh_tokens`
- `_id`: ObjectId
- `user_id`: ObjectId
- `token_hash`: string (unique HMAC-SHA256)
- `expires_at`: UTC datetime (TTL `expireAfterSeconds: 0`)
- `revoked_at`: UTC datetime | null
- `created_at`: UTC datetime

### `password_reset_tokens`
- `_id`: ObjectId
- `user_id`: ObjectId
- `token_hash`: string (unique HMAC-SHA256)
- `expires_at`: UTC datetime (TTL `expireAfterSeconds: 0`)
- `used_at`: UTC datetime | null
- `created_at`: UTC datetime
