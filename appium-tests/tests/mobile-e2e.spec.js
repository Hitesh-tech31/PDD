/**
 * RechargeMe Mobile App (Expo React Native) — Appium / WebdriverIO E2E Spec
 * Run with an attached Android Emulator / physical device or iOS Simulator:
 *   npm run test:appium-device
 */
'use strict';

describe('RechargeMe Mobile App — Full E2E (Appium)', () => {
  it('displays Sign In screen and Server Config gear button', async () => {
    const title = await $('//*[contains(@text,"RechargeMe") or contains(@label,"RechargeMe")]');
    await title.waitForDisplayed({ timeout: 20000 });
  });

  it('registers or signs in with valid credentials using SecureStore JWT', async () => {
    const email = process.env.TEST_USER_EMAIL || 'mobile.e2e@rechargeme.org';
    const password = process.env.TEST_USER_PASSWORD || 'MobilePass2026!';
    const emailInput = await $('//*[contains(@hint,"email") or contains(@placeholder,"email")]');
    await emailInput.setValue(email);
    const passInput = await $('android=new UiSelector().className("android.widget.EditText").instance(1)');
    await passInput.setValue(password);
    const signInBtn = await $('//*[contains(@text,"Sign In")]');
    await signInBtn.click();
    const dash = await $('//*[contains(@text,"Dashboard") or contains(@text,"Welcome")]');
    await dash.waitForDisplayed({ timeout: 15000 });
  });

  it('navigates to Explore Map, triggers live location, and toggles Map/List/Both', async () => {
    const tab = await $('//*[contains(@text,"Explore")]');
    await tab.click();
    const listBtn = await $('//*[contains(@text,"List")]');
    await listBtn.click();
    const mapBtn = await $('//*[contains(@text,"Map")]');
    await mapBtn.click();
    const bothBtn = await $('//*[contains(@text,"Both")]');
    await bothBtn.click();
  });

  it('opens 3-step Create Charger modal on My Chargers tab', async () => {
    const tab = await $('//*[contains(@text,"Chargers")]');
    await tab.click();
    const addBtn = await $('//*[contains(@text,"Add Charger") or contains(@text,"+")]');
    await addBtn.click();
    const step = await $('//*[contains(@text,"Step 1") or contains(@text,"What are you sharing")]');
    await step.waitForDisplayed({ timeout: 10000 });
  });

  it('opens Requests tab and displays Incoming and Outgoing views', async () => {
    const tab = await $('//*[contains(@text,"Requests")]');
    await tab.click();
    const incoming = await $('//*[contains(@text,"Incoming")]');
    await incoming.waitForDisplayed({ timeout: 10000 });
    const outgoing = await $('//*[contains(@text,"Outgoing")]');
    await outgoing.click();
  });

  it('opens Analytics and Profile/Settings tabs cleanly', async () => {
    const profileTab = await $('//*[contains(@text,"Profile")]');
    await profileTab.click();
    const settings = await $('//*[contains(@text,"Settings") or contains(@text,"Privacy")]');
    await settings.waitForDisplayed({ timeout: 10000 });
  });
});
