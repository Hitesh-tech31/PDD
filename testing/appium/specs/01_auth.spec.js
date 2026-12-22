const assert = require('assert');

const TEST_EMAIL = process.env.TEST_USER_EMAIL || 'appium.user@rechargeme.org';
const TEST_PASSWORD = process.env.TEST_USER_PASSWORD || 'AppiumUser123';
const API_URL = process.env.TEST_API_BASE_URL || 'http://10.0.2.2:8000/api';

describe('RechargeMe Mobile — 01 Authentication & Server Config', () => {
  it('displays Sign In screen and Server URL preset switcher', async () => {
    const title = await $('//*[contains(@text,"Sign in to RechargeMe")]');
    await title.waitForDisplayed({ timeout: 20000 });
    assert.ok(await title.isDisplayed());

    const serverBtn = await $('//*[contains(@text,"Server URL")]');
    await serverBtn.click();

    const modalTitle = await $('//*[contains(@text,"Backend Server URL")]');
    await modalTitle.waitForDisplayed();

    const input = await $('//android.widget.EditText');
    await input.setValue(API_URL);

    const saveBtn = await $('//*[contains(@text,"Save Server URL")]');
    await saveBtn.click();
  });

  it('rejects invalid credentials with error banner', async () => {
    const inputs = await $$('//android.widget.EditText');
    await inputs[0].setValue('wrong@example.com');
    await inputs[1].setValue('WrongPass1');
    await $('//*[contains(@text,"Sign In")]').click();

    const err = await $('//*[contains(@text,"Invalid")]');
    await err.waitForDisplayed({ timeout: 10000 });
    assert.ok(await err.isDisplayed());
  });

  it('navigates to Create Account and back', async () => {
    await $('//*[contains(@text,"Create free account")]').click();
    const createTitle = await $('//*[contains(@text,"Create Account")]');
    await createTitle.waitForDisplayed();
    await $('//*[contains(@text,"Sign in")]').click();
    await $('//*[contains(@text,"Sign in to RechargeMe")]').waitForDisplayed();
  });

  it('signs in successfully and persists session onto Dashboard', async () => {
    const inputs = await $$('//android.widget.EditText');
    await inputs[0].setValue(TEST_EMAIL);
    await inputs[1].setValue(TEST_PASSWORD);
    await $('//*[contains(@text,"Sign In")]').click();

    const greeting = await $('//*[contains(@text,"Hi,")]');
    await greeting.waitForDisplayed({ timeout: 15000 });
    assert.ok(await greeting.isDisplayed());
  });

  it('opens Forgot Password flow cleanly', async () => {
    await $('//*[contains(@text,"Profile")]').click();
    await $('//*[contains(@text,"Sign Out")]').click();
    await $('//*[contains(@text,"Forgot password?")]').click();
    await $('//*[contains(@text,"Reset Password")]').waitForDisplayed();
    await $('//*[contains(@text,"Back to Sign In")]').click();
  });
});
