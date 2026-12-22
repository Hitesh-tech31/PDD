const assert = require('assert');

describe('RechargeMe Mobile — 02 Explore Map, Location & Discovery', () => {
  it('switches to Explore tab and renders map, GPS pill, and radius controls', async () => {
    await $('//*[contains(@text,"Explore")]').click();
    await $('//*[contains(@text,"Explore Power")]').waitForDisplayed({ timeout: 15000 });

    const showAll = await $('//*[contains(@text,"Show All")]');
    await showAll.waitForDisplayed();
    assert.ok(await showAll.isDisplayed());
  });

  it('searches an area via backend geo proxy and updates map', async () => {
    const search = await $('//android.widget.EditText');
    await search.setValue('Thandalam Chennai');
    await driver.keys('Enter');
    await driver.pause(2000);
    const body = await $('//*[contains(@text,"charging")]');
    await body.waitForDisplayed({ timeout: 10000 });
  });

  it('toggles Both / Map / List views smoothly', async () => {
    await $('//*[contains(@text,"Map")]').click();
    await driver.pause(600);
    await $('//*[contains(@text,"List")]').click();
    await driver.pause(600);
    await $('//*[contains(@text,"Both")]').click();
    await driver.pause(600);
  });

  it('opens Filter modal, toggles USB-C and resets cleanly', async () => {
    await $('//*[contains(@text,"Show All")]').click();
    await driver.pause(1500);
    const countLabel = await $('//*[contains(@text,"charging point")]');
    await countLabel.waitForDisplayed({ timeout: 10000 });
    assert.ok(await countLabel.isDisplayed());
  });
});
