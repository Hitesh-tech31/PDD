# RechargeMe Mobile App (React Native + Expo)

Cross-platform Android & iOS mobile application powered by the **exact same FastAPI backend** (`backend/`) and **MongoDB Atlas (`2dsphere`)** database as the web application.

## Features Implemented

- **Authentication (`expo-secure-store`)**: Sign In, Register, Forgot/Reset Password, Bearer JWT + automatic `401` refresh-token rotation.
- **Dashboard**: Active session hero with live elapsed timer & borrower Pickup/Return PIN, quick charger Online/Offline toggle, Battery Rescues / Trust Score / Pending Requests / Listings stats, weekly activity bars, connector usage, insights, and recent sessions.
- **Explore Power Map (`react-native-maps` + `expo-location`)**:
  - 3-step live location detection (High-accuracy GPS → Balanced accuracy → Backend `/api/geo/ip-locate` fallback).
  - Area search autocomplete (`/api/geo/search`), radius pills (`1 km` → `50 km` + **`Show All`** nearest first), connector/device/sharing filters, walking route `<Polyline>`, and `Your Listing` owner guard.
- **My Chargers**: Full CRUD with simplified 3-step Create/Edit Recharge Point modal (interactive map pin picker + `Use My Location` + area search + collapsible optional fields), one-click Online/Offline toggle, and delete confirmation.
- **Requests & Handover PINs**: Incoming (Lending) & Outgoing (Borrowing) tabs, status filter pills, Approve/Decline/Cancel, 4-digit Pickup & Return PIN verification modal, unlocked meeting instructions + one-tap Call button, and mutual Rate Exchange review modal.
- **Analytics**: Personal & Community scopes with Battery Rescues, kWh shared, avg duration, CO₂ saved, Day-of-Week chart, and Connector demand bars.
- **Profile & Settings**: Profile editing, trust score & recent reviews, email/phone privacy toggles, JSON data export (native Share sheet), Sign Out, Delete Account, and **Backend API Server URL** switcher right inside the app.

## Backend URL Configuration

| Target | Default URL |
|---|---|
| **Physical Phone (Expo Go on Wi-Fi)** | `http://192.168.1.11:8000/api` *(tap **Server URL** on Login or Profile to change)* |
| **Android Emulator** | `http://10.0.2.2:8000/api` |
| **iOS Simulator** | `http://localhost:8000/api` |

Make sure your FastAPI backend is started with `--host 0.0.0.0` (so phones on the same Wi-Fi can reach port `8000`):

```powershell
cd d:\PDD\RechargeME\backend
.\venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
```

## Run the Mobile App

```powershell
cd d:\PDD\RechargeME\mobile
npm install
npx expo start
```

- Scan the QR code with **Expo Go** on Android or iOS (same Wi-Fi network as your PC).
- Press `a` for Android emulator or `i` for iOS simulator.
- If Windows Firewall blocks port `8000` on your phone, allow inbound TCP `8000` on your **Private** network profile.
