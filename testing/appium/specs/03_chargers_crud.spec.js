const assert = require('assert');

describe('RechargeMe Mobile — 03 My Chargers CRUD (3-Step Flow)', () => {
  const uniqueTitle = `Appium 65W Test ${Date.now().toString().slice(-4)}`;

  it('opens My Chargers tab and launches 3-step Create Recharge Point modal', async () => {
    await $('//*[contains(@text,"My Chargers")]').click();
    await $('//*[contains(@text,"Add")]').click();
    await $('//*[contains(@text,"Create a Recharge Point")]').waitForDisplayed({ timeout: 10000 });
  });

  it('creates a new recharge point with connectors and private pickup note', async () => {
    const inputs = await $$('//android.widget.EditText');
    await inputs[0].setValue(uniqueTitle); // Title
    await $('//*[contains(@text,"Power Bank")]').click();
    await $('//*[contains(@text,"USB-C")]').click();

    await driver.execute('mobile: scrollGesture', {
      left: 100, top: 400, width: 600, height: 800, direction: 'down', percent: 0.7,
    });

    const allInputs = await $$('//android.widget.EditText');
    const len = allInputs.length;
    await allInputs[len - 2].setValue('Appium Test Plaza');
    await allInputs[len - 1].setValue('Meet at front desk counter 1.');

    await $('//*[contains(@text,"Publish Recharge Point")]').click();
    const created = await $(`//*[contains(@text,"${uniqueTitle}")]`);
    await created.waitForDisplayed({ timeout: 15000 });
    assert.ok(await created.isDisplayed());
  });

  it('toggles charger status Online -> Offline -> Online', async () => {
    await $('//*[contains(@text,"Online")]').click();
    await $('//*[contains(@text,"Offline")]').waitForDisplayed({ timeout: 10000 });
    await $('//*[contains(@text,"Offline")]').click();
    await $('//*[contains(@text,"Online")]').waitForDisplayed({ timeout: 10000 });
  });
});
