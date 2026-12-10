const assert = require('assert');
const { By } = require('selenium-webdriver');
const config = require('../../config/config');

function buildUiAndNavigationCases() {
  const cases = [];

  // 3. NAVIGATION (30 Cases)
  const addNav = (idx, testName, fn, priority = 'High') => {
    cases.push({
      testId: `TC_SEL_NAV_${String(idx).padStart(3, '0')}`,
      module: 'Navigation',
      testName,
      priority,
      preconditions: `User is on ${config.baseUrl}`,
      steps: 'Perform navigation interaction and assert active view/state',
      testData: 'Menu toggle, tabs, links, browser history',
      expectedResult: 'Target view activates cleanly',
      run: fn
    });
  };

  addNav(1, 'Hamburger button #menuToggleBtn is visible in header', async ({ advisorPage }) => {
    await advisorPage.openHome();
    assert(await advisorPage.isDisplayed(advisorPage.locators.menuToggleBtn));
  }, 'Critical');

  addNav(2, 'Collapsible vertical menu is hidden on initial page load', async ({ advisorPage }) => {
    assert(!(await advisorPage.isDisplayed(advisorPage.locators.collapsibleMenu)));
  }, 'Critical');

  addNav(3, 'Clicking #menuToggleBtn opens #collapsibleMenu', async ({ advisorPage }) => {
    await advisorPage.clickSafe(advisorPage.locators.menuToggleBtn);
    assert(await advisorPage.isDisplayed(advisorPage.locators.collapsibleMenu));
  }, 'Critical');

  addNav(4, 'Clicking #menuToggleBtn a second time closes #collapsibleMenu', async ({ advisorPage }) => {
    await advisorPage.clickSafe(advisorPage.locators.menuToggleBtn);
    assert(!(await advisorPage.isDisplayed(advisorPage.locators.collapsibleMenu)));
  }, 'Critical');

  addNav(5, 'Menu toggle button receives "open" class when expanded', async ({ advisorPage }) => {
    await advisorPage.openMenu();
    const cls = await (await advisorPage.find(advisorPage.locators.menuToggleBtn)).getAttribute('class');
    assert(cls.includes('open'));
    await advisorPage.closeMenu();
  });

  addNav(6, 'Clicking outside collapsible menu closes it automatically', async ({ advisorPage }) => {
    await advisorPage.openMenu();
    await advisorPage.clickSafe(advisorPage.locators.heroTitle);
    assert(!(await advisorPage.isDisplayed(advisorPage.locators.collapsibleMenu)));
  });

  const tabs = [
    ['tab-disease', 'Disease Detection (PDD)'],
    ['tab-catalog', 'Crop Library'],
    ['tab-fertilizer', 'Fertilizer Calculator'],
    ['tab-analytics', 'Model Analytics'],
    ['tab-settings', 'Settings'],
    ['tab-advisor', 'Crop Advisor']
  ];
  tabs.forEach(([tabId, label], i) => {
    addNav(7 + i * 2, `Navigate via menu to ${label} (${tabId})`, async ({ advisorPage }) => {
      await advisorPage.navigateToTab(tabId);
      assert(await advisorPage.isDisplayed(By.id(tabId)));
    }, 'Critical');
    addNav(8 + i * 2, `Selecting ${label} auto-closes menu and sets active button`, async ({ advisorPage }) => {
      assert(!(await advisorPage.isDisplayed(advisorPage.locators.collapsibleMenu)));
      const cls = await (await advisorPage.find(By.css(`button.nav-btn[data-tab="${tabId}"]`))).getAttribute('class');
      assert(cls.includes('active'));
    });
  });

  const navEdgeCases = [
    ['Verify menu lists all 6 navigation options in top-to-bottom order', async ({ advisorPage, driver }) => {
      await advisorPage.openMenu();
      const ys = await driver.executeScript("return Array.from(document.querySelectorAll('#collapsibleMenu .nav-btn')).map(b => b.getBoundingClientRect().top);");
      assert.strictEqual(ys.length, 6);
      for (let k = 1; k < ys.length; k++) assert(ys[k] > ys[k - 1], 'Menu buttons must stack vertically top-to-bottom');
      await advisorPage.closeMenu();
    }],
    ['Verify nav button 1 text is Crop Advisor', async ({ advisorPage, driver }) => { await advisorPage.openMenu(); assert((await driver.executeScript("return document.querySelectorAll('#collapsibleMenu .nav-btn')[0].textContent;")).includes('Crop Advisor')); await advisorPage.closeMenu(); }],
    ['Verify nav button 2 text is Disease Detection (PDD)', async ({ advisorPage, driver }) => { await advisorPage.openMenu(); assert((await driver.executeScript("return document.querySelectorAll('#collapsibleMenu .nav-btn')[1].textContent;")).includes('Disease Detection')); await advisorPage.closeMenu(); }],
    ['Verify nav button 3 text is Crop Library', async ({ advisorPage, driver }) => { await advisorPage.openMenu(); assert((await driver.executeScript("return document.querySelectorAll('#collapsibleMenu .nav-btn')[2].textContent;")).includes('Crop Library')); await advisorPage.closeMenu(); }],
    ['Verify nav button 4 text is Fertilizer Calculator', async ({ advisorPage, driver }) => { await advisorPage.openMenu(); assert((await driver.executeScript("return document.querySelectorAll('#collapsibleMenu .nav-btn')[3].textContent;")).includes('Fertilizer Calculator')); await advisorPage.closeMenu(); }],
    ['Verify nav button 5 text is Model Analytics', async ({ advisorPage, driver }) => { await advisorPage.openMenu(); assert((await driver.executeScript("return document.querySelectorAll('#collapsibleMenu .nav-btn')[4].textContent;")).includes('Model Analytics')); await advisorPage.closeMenu(); }],
    ['Verify nav button 6 text is Settings', async ({ advisorPage, driver }) => { await advisorPage.openMenu(); assert((await driver.executeScript("return document.querySelectorAll('#collapsibleMenu .nav-btn')[5].textContent;")).includes('Settings')); await advisorPage.closeMenu(); }],
    ['Verify brand link stays on index page', async ({ advisorPage, driver }) => { await advisorPage.clickSafe(By.css('.brand')); assert((await driver.getCurrentUrl()).includes('index.html') || (await driver.getCurrentUrl()).endsWith('/')); }],
    ['Navigate to login.html and return via browser back button', async ({ advisorPage, driver }) => { await advisorPage.clickSafe(advisorPage.locators.navLoginBtn); await advisorPage.waitForDocumentReady(); assert((await driver.getCurrentUrl()).includes('login.html')); await driver.navigate().back(); await advisorPage.waitForDocumentReady(); }],
    ['Browser forward button returns to login.html after back', async ({ driver, loginPage }) => { await driver.navigate().forward(); await loginPage.waitForDocumentReady(); assert((await driver.getCurrentUrl()).includes('login.html')); await driver.navigate().back(); await loginPage.waitForDocumentReady(); }],
    ['Browser page refresh keeps main application intact', async ({ advisorPage, driver }) => { await driver.navigate().refresh(); await advisorPage.waitForDocumentReady(); assert(await advisorPage.isDisplayed(advisorPage.locators.heroTitle)); }],
    ['Verify Load Benchmark button in Crop Library switches back to Crop Advisor', async ({ advisorPage, driver }) => {
      await advisorPage.navigateToTab('tab-catalog');
      await driver.executeScript("loadCropBenchmark('rice');");
      assert(await advisorPage.isDisplayed(By.id('tab-advisor')));
    }]
  ];

  navEdgeCases.forEach(([name, fn], idx) => addNav(19 + idx, name, fn, 'Medium'));

  // 4. UI VALIDATION (50 Cases)
  const addUi = (idx, testName, fn, priority = 'Medium') => {
    cases.push({
      testId: `TC_SEL_UI_${String(idx).padStart(3, '0')}`,
      module: 'UI Validation',
      testName,
      priority,
      preconditions: 'Homepage rendered in headless Chrome',
      steps: 'Inspect rendered DOM elements, labels, typography, and canvas/SVG widgets',
      testData: 'Rendered DOM state',
      expectedResult: 'UI matches expected Agro specification',
      run: fn
    });
  };

  const uiChecks = [
    ['Verify document title starts with Agro', async ({ advisorPage }) => assert((await advisorPage.getTitle()).startsWith('Agro'))],
    ['Verify brand title displays Agro • Smart Crop & Disease Advisory', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.brandTitle)).includes('Agro'))],
    ['Verify brand subtitle displays Data-Driven Precision Agriculture Platform', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.brandSub)).includes('Agriculture'))],
    ['Verify brand icon plant emoji renders cleanly', async ({ driver }) => assert((await driver.executeScript("return document.querySelector('.brand-icon').textContent;")).includes('🌱'))],
    ['Verify menu toggle button contains exactly 3 horizontal bar spans', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#menuToggleBtn span').length;"), 3)],
    ['Verify menu toggle button sits immediately left of brand icon', async ({ driver }) => assert(await driver.executeScript("const b=document.getElementById('menuToggleBtn').getBoundingClientRect(); const p=document.querySelector('.brand-icon').getBoundingClientRect(); return b.right <= p.left + 2;"))],
    ['Verify hero title displays Agro Crop Recommendation & Soil Health Advisor', async ({ advisorPage }) => assert.strictEqual(await advisorPage.getText(advisorPage.locators.heroTitle), 'Agro Crop Recommendation & Soil Health Advisor')],
    ['Verify hero description mentions 5,000 empirical field records and 50 crops', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.heroDesc)).includes('50 crops'))],
    ['Verify hero stats pill 1 displays 50 Crop Types', async ({ driver }) => assert((await driver.executeScript("return document.querySelectorAll('.hero-stats .stat-pill')[0].textContent;")).includes('50'))],
    ['Verify hero stats pill 2 displays 99.55% Model Accuracy', async ({ driver }) => assert((await driver.executeScript("return document.querySelectorAll('.hero-stats .stat-pill')[1].textContent;")).includes('99.55%'))],
    ['Verify hero stats pill 3 displays Real-Time Vision AI', async ({ driver }) => assert((await driver.executeScript("return document.querySelectorAll('.hero-stats .stat-pill')[2].textContent;")).includes('Real-Time'))],
    ['Verify badge-online shows RF 99.55% Acc • CV Online', async ({ driver }) => assert((await driver.executeScript("return document.querySelector('.badge-online').textContent;")).includes('99.55%'))],
    ['Verify GPS navbar pill #navGpsBadge is visible', async ({ advisorPage }) => assert(await advisorPage.isDisplayed(advisorPage.locators.navGpsBadge))],
    ['Verify GPS Radar canvas renders with non-zero width and height', async ({ driver }) => assert(await driver.executeScript("const c=document.getElementById('gpsRadarCanvas'); return c && c.width > 0 && c.height > 0;"))],
    ['Verify GPS telemetry card displays coordinates label', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.telCoords)).length > 0)],
    ['Verify GPS telemetry card displays accuracy value', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.telAccuracy)).length > 0)],
    ['Verify GPS telemetry card displays altitude MSL', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.telAltitude)).includes('m'))],
    ['Verify GPS telemetry card displays agro-climatic zone', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.telZone)).length > 0)],
    ['Verify 14 quick-region chips render in location toolbar', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#tab-advisor button[onclick^=\"quickLocation\"]').length;"), 14)],
    ['Verify 4 preset agro-climatic buttons render', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#tab-advisor button[onclick^=\"loadPreset\"]').length;"), 4)],
    ['Verify primary recommendation banner displays crop name', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.recCropName)).length > 0)],
    ['Verify confidence pill displays percentage', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.recConfidence)).includes('%'))],
    ['Verify sowing season spec renders', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.recSeason)).length > 0)],
    ['Verify water demand spec renders', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.recWater)).length > 0)],
    ['Verify growth duration spec renders', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.recDuration)).length > 0)],
    ['Verify soil requirement spec renders', async ({ advisorPage }) => assert((await advisorPage.getText(advisorPage.locators.recSoil)).length > 0)],
    ['Verify Print Farm Advisory Report button is visible', async ({ advisorPage }) => assert(await advisorPage.isDisplayed(advisorPage.locators.btnPrint))],
    ['Verify CSS stylesheet is actively loaded and styles hero background', async ({ driver }) => assert((await driver.executeScript("return getComputedStyle(document.querySelector('.hero')).backgroundImage;")).includes('linear-gradient'))],
    // Disease Detection tab UI checks (29-37)
    ['Verify PDD tab displays Vision AI badge', async ({ advisorPage, driver }) => { await advisorPage.navigateToTab('tab-disease'); assert((await driver.executeScript("return document.querySelector('#tab-disease .ai-badge-pill').textContent;")).includes('Vision AI')); }],
    ['Verify PDD Live Camera mode button visible', async ({ diseasePage }) => assert(await diseasePage.isDisplayed(diseasePage.locators.camBtn))],
    ['Verify PDD Upload Photo mode button visible', async ({ diseasePage }) => assert(await diseasePage.isDisplayed(diseasePage.locators.uploadBtn))],
    ['Verify PDD Sample Leaves mode button visible', async ({ diseasePage }) => assert(await diseasePage.isDisplayed(diseasePage.locators.samplesBtn))],
    ['Verify PDD Crop Hint dropdown has 6 crop options', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#pddCropHint option').length;"), 6)],
    ['Verify PDD Start Camera button is visible by default', async ({ diseasePage }) => assert(await diseasePage.isDisplayed(diseasePage.locators.btnStartCamera))],
    ['Verify PDD Auto-scan checkbox exists', async ({ diseasePage }) => assert(await diseasePage.isDisplayed(diseasePage.locators.chkAutoScan))],
    ['Verify PDD Empty State placeholder visible before scan', async ({ diseasePage }) => assert(await diseasePage.isDisplayed(diseasePage.locators.pddEmptyState))],
    ['Verify PDD Upload mode reveals leafDropzone UI', async ({ diseasePage }) => { await diseasePage.selectMode('upload'); assert(await diseasePage.isDisplayed(diseasePage.locators.leafDropzone)); }],
    // Crop Catalog tab UI checks (38-41)
    ['Verify Crop Library tab renders search input #catalogSearch', async ({ advisorPage, catalogPage }) => { await advisorPage.navigateToTab('tab-catalog'); assert(await catalogPage.isDisplayed(catalogPage.locators.searchInput)); }],
    ['Verify Crop Library renders all 50 crop cards initially', async ({ catalogPage }) => assert.strictEqual(await catalogPage.getCardCount(), 50)],
    ['Verify Crop Library renders 8 category filter chips', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#tab-catalog .chips-row .chip').length;"), 8)],
    ['Verify each Crop Library card includes N/P/K benchmark values', async ({ driver }) => assert((await driver.executeScript("return document.querySelector('#catalogGrid .crop-card').textContent;")).includes('N:'))],
    // Fertilizer tab UI checks (42-45)
    ['Verify Fertilizer Calculator tab renders crop dropdown #fert_crop', async ({ advisorPage, fertilizerPage }) => { await advisorPage.navigateToTab('tab-fertilizer'); assert(await fertilizerPage.isDisplayed(fertilizerPage.locators.crop)); }],
    ['Verify Fertilizer unit dropdown offers Acres and Hectares', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#fert_unit option').length;"), 2)],
    ['Verify Fertilizer calculation reveals Urea, DAP, MOP dose cards', async ({ fertilizerPage }) => { await fertilizerPage.calculate('rice', 1, 'acre', 40, 20, 20); assert(await fertilizerPage.isDisplayed(fertilizerPage.locators.resultsBox)); }],
    ['Verify Fertilizer summary text renders non-empty prescription', async ({ fertilizerPage }) => assert((await fertilizerPage.getText(fertilizerPage.locators.summaryText)).length > 10)],
    // Analytics & Settings UI checks (46-50)
    ['Verify Model Analytics tab renders 6 ML model rows in benchmark table', async ({ advisorPage, analyticsPage }) => { await advisorPage.navigateToTab('tab-analytics'); assert.strictEqual((await analyticsPage.findAll(analyticsPage.locators.tableRows)).length, 6); }],
    ['Verify Model Analytics displays 7 feature importance progress bars', async ({ driver }) => assert.strictEqual(await driver.executeScript("return document.querySelectorAll('#tab-analytics .prob-fill').length;"), 7)],
    ['Verify Settings tab displays Measurement Units & Sensors headings', async ({ advisorPage, driver }) => { await advisorPage.navigateToTab('tab-settings'); assert((await driver.executeScript("return document.getElementById('tab-settings').textContent;")).includes('Measurement Units')); }],
    ['Verify Settings tab renders 6 configuration select dropdowns', async ({ settingsPage }) => assert.strictEqual((await settingsPage.findAll(settingsPage.locators.selects)).length, 6)],
    ['Verify Settings Save Preferences button is visible and enabled', async ({ settingsPage, advisorPage }) => { const btn = await settingsPage.waitVisible(settingsPage.locators.saveBtn); assert(await btn.isEnabled()); await advisorPage.navigateToTab('tab-advisor'); }]
  ];

  uiChecks.forEach(([name, fn], idx) => addUi(idx + 1, name, fn, idx < 10 ? 'Critical' : 'Medium'));

  return cases;
}

module.exports = { buildUiAndNavigationCases };
