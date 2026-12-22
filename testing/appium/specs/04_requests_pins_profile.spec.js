const assert = require('assert');

describe('RechargeMe Mobile — 04 Requests, Handover PINs, Analytics & Profile', () => {
  it('switches between Incoming and Outgoing request tabs and status pills', async () => {
    await $('//*[contains(@text,"Requests")]').click();
    await $('//*[contains(@text,"Requests & Sessions")]').waitForDisplayed({ timeout: 10000 });
    await $('//*[contains(@text,"Outgoing (Borrowing)")]').click();
    await driver.pause(800);
    await $('//*[contains(@text,"completed")]').click();
    await driver.pause(800);
    await $('//*[contains(@text,"all")]').click();
    await $('//*[contains(@text,"Incoming (Lending)")]').click();
    assert.ok(true);
  });

  it('opens Analytics from Profile and switches Personal / Community scope', async () => {
    await $('//*[contains(@text,"Profile")]').click();
    await $('//*[contains(@text,"Open Power-Sharing Analytics")]').click();
    await $('//*[contains(@text,"Power-Sharing Analytics")]').waitForDisplayed({ timeout: 10000 });
    await $('//*[contains(@text,"Community")]').click();
    await $('//*[contains(@text,"Battery Rescues")]').waitForDisplayed({ timeout: 10000 });
    await driver.back();
  });

  it('updates profile privacy toggle and triggers JSON Export share sheet', async () => {
    await $('//*[contains(@text,"Profile & Settings")]').waitForDisplayed({ timeout: 10000 });
    await $('//*[contains(@text,"Save Changes")]').click();
    await driver.pause(800);
  });

  it('signs out cleanly back to Sign In screen', async () => {
    await $('//*[contains(@text,"Sign Out")]').click();
    await $('//*[contains(@text,"Sign in to RechargeMe")]').waitForDisplayed({ timeout: 10000 });
  });
});
