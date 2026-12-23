require('dotenv').config();

exports.config = {
  runner: 'local',
  hostname: process.env.APPIUM_HOST || '127.0.0.1',
  port: Number(process.env.APPIUM_PORT || 4723),
  path: '/',
  specs: ['./tests/**/*.spec.js'],
  maxInstances: 1,
  capabilities: [
    process.env.APPIUM_PLATFORM === 'iOS'
      ? {
          platformName: 'iOS',
          'appium:automationName': 'XCUITest',
          'appium:deviceName': process.env.IOS_DEVICE_NAME || 'iPhone 15',
          'appium:platformVersion': process.env.IOS_PLATFORM_VERSION || '17.0',
          'appium:bundleId': process.env.IOS_BUNDLE_ID || 'com.rechargeme.app',
          'appium:autoAcceptAlerts': true,
        }
      : {
          platformName: 'Android',
          'appium:automationName': 'UiAutomator2',
          'appium:deviceName': process.env.ANDROID_DEVICE_NAME || 'Android Emulator',
          'appium:platformVersion': process.env.ANDROID_PLATFORM_VERSION || '14.0',
          ...(process.env.ANDROID_APP_PATH
            ? { 'appium:app': process.env.ANDROID_APP_PATH }
            : {
                'appium:appPackage': process.env.ANDROID_APP_PACKAGE || 'com.rechargeme.app',
                'appium:appActivity': process.env.ANDROID_APP_ACTIVITY || '.MainActivity',
              }),
          'appium:noReset': false,
          'appium:autoGrantPermissions': true,
          'appium:newCommandTimeout': 120,
        },
  ],
  logLevel: 'info',
  bail: 0,
  waitforTimeout: 15000,
  connectionRetryTimeout: 120000,
  connectionRetryCount: 2,
  framework: 'mocha',
  reporters: ['spec'],
  mochaOpts: {
    ui: 'bdd',
    timeout: 90000,
  },
};
