# RechargeMe Mobile E2E Tests (Appium + WebdriverIO + Node.js)

Standalone Node.js Appium E2E suite testing the **React Native + Expo** mobile app (`../../mobile/`) end-to-end across Android & iOS.

## Suite Coverage

| Spec File | Flow Covered |
|---|---|
| `specs/01_auth.spec.js` | Server URL config, invalid login error, Register navigation, Sign In persistence, Forgot Password |
| `specs/02_explore_map.spec.js` | Live GPS badge, area search proxy, Both/Map/List view toggle, `Show All` charger discovery |
| `specs/03_chargers_crud.spec.js` | 3-step Create Recharge Point modal, connector chips, private note, Online/Offline toggle |
| `specs/04_requests_pins_profile.spec.js` | Incoming/Outgoing request tabs, status pills, Analytics Community/Personal scope, Profile save, Sign Out |

## Prerequisites

1. **Node.js 18+**
2. **Android SDK + Emulator** (or physical Android device with USB debugging enabled and verified via `adb devices`)
3. **RechargeMe FastAPI backend** running on `0.0.0.0:8000`
4. **Built APK** or development build installed (`com.rechargeme.app`)

## Setup & Execution

```powershell
cd d:\PDD\RechargeME\testing\appium
copy .env.example .env
npm install

# Terminal 1: start Appium 2 server
npx appium

# Terminal 2: run all E2E specs
npm test

# Run individual spec
npm run test:auth
npm run test:explore
npm run test:chargers
npm run test:requests

# Syntax check (no emulator required)
npm run check
```

## Notes
- Android Emulator reaches your local PC FastAPI server at `http://10.0.2.2:8000/api`.
- Physical device on Wi-Fi reaches it at `http://<PC-LAN-IP>:8000/api`.
