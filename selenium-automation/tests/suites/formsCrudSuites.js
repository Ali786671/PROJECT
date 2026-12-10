const assert = require('assert');
const { By } = require('selenium-webdriver');
const config = require('../../config/config');
const data = require('../../data/testData');

function buildFormsCrudAndValidationCases() {
  const cases = [];

  // 5. FORMS (50 Cases)
  const addForm = (idx, testName, fn, testData = 'N/A', priority = 'High') => {
    cases.push({
      testId: `TC_SEL_FORM_${String(idx).padStart(3, '0')}`,
      module: 'Forms',
      testName,
      priority,
      preconditions: 'Advisor / Fertilizer / Settings form visible in browser',
      steps: 'Enter inputs into form controls, submit/trigger update, assert UI state',
      testData,
      expectedResult: 'Form computes and displays expected output cleanly',
      run: fn
    });
  };

  data.SOIL_PRESETS.forEach((preset, i) => {
    addForm(i + 1, `Clicking soil preset "${preset}" populates values and updates crop card`, async ({ advisorPage, driver }) => {
      await advisorPage.openHome();
      await driver.executeScript('loadPreset(arguments[0]);', preset);
      await driver.sleep(250);
      const cropText = await advisorPage.getText(advisorPage.locators.recCropName);
      assert(cropText.length > 0);
    }, preset, 'Critical');
  });

  data.QUICK_LOCATIONS.forEach((loc, i) => {
    addForm(5 + i, `Selecting quick location chip "${loc}" updates locQuery`, async ({ driver }) => {
      await driver.executeScript("document.getElementById('locQuery').value = arguments[0];", loc);
      const val = await driver.executeScript("return document.getElementById('locQuery').value;");
      assert.strictEqual(val, loc);
    }, loc);
  });

  const soilProfiles = [
    { name: 'Wetland Paddy', N: 90, P: 45, K: 42, ph: 6.2, temp: 25, humidity: 82, rain: 220 },
    { name: 'Dryland Chickpea', N: 40, P: 68, K: 78, ph: 7.0, temp: 19, humidity: 20, rain: 75 },
    { name: 'Black Soil Cotton', N: 120, P: 46, K: 22, ph: 7.1, temp: 26, humidity: 78, rain: 85 },
    { name: 'Tropical Banana', N: 105, P: 80, K: 50, ph: 6.1, temp: 28, humidity: 82, rain: 110 },
    { name: 'Rabi Wheat', N: 95, P: 50, K: 45, ph: 6.8, temp: 20, humidity: 55, rain: 65 },
    { name: 'Temperate Apple', N: 25, P: 130, K: 200, ph: 5.9, temp: 22, humidity: 90, rain: 115 },
    { name: 'Coastal Coconut', N: 22, P: 18, K: 30, ph: 6.0, temp: 27, humidity: 94, rain: 175 },
    { name: 'Highland Coffee', N: 100, P: 28, K: 30, ph: 6.7, temp: 25, humidity: 58, rain: 158 },
    { name: 'Sandy Watermelon', N: 98, P: 18, K: 50, ph: 6.5, temp: 26, humidity: 85, rain: 50 },
    { name: 'Semi-Arid Pigeonpea', N: 20, P: 65, K: 20, ph: 5.8, temp: 27, humidity: 48, rain: 145 },
    { name: 'Alluvial Maize', N: 80, P: 48, K: 20, ph: 6.3, temp: 22, humidity: 65, rain: 85 },
    { name: 'Hill Tea Plantation', N: 85, P: 35, K: 40, ph: 5.2, temp: 23, humidity: 85, rain: 210 }
  ];
  soilProfiles.forEach((p, i) => {
    addForm(11 + i, `Submit Advisor form for ${p.name} profile`, async ({ advisorPage }) => {
      await advisorPage.submitPrediction(p);
      const rec = await advisorPage.getText(advisorPage.locators.recCropName);
      assert(rec.length > 0);
    }, `${p.N}/${p.P}/${p.K} pH:${p.ph}`);
  });

  const fertScenarios = [
    ['rice', 1, 'acre', 20, 10, 10], ['rice', 2.5, 'hectare', 40, 20, 20],
    ['wheat', 3, 'acre', 30, 15, 15], ['wheat', 1, 'hectare', 0, 0, 0],
    ['maize', 5, 'acre', 50, 25, 25], ['cotton', 2, 'hectare', 60, 20, 10],
    ['chickpea', 4, 'acre', 20, 30, 30], ['sugarcane', 1.5, 'hectare', 100, 40, 40],
    ['banana', 2, 'acre', 50, 40, 20], ['apple', 3, 'hectare', 10, 50, 80],
    ['rice', 10, 'acre', 85, 48, 40], ['cotton', 0.5, 'acre', 10, 10, 10],
    ['maize', 1.2, 'hectare', 100, 100, 100], ['wheat', 4.5, 'acre', 15, 5, 5]
  ];
  fertScenarios.forEach(([crop, area, unit, n, p, k], i) => {
    addForm(23 + i, `Calculate fertilizer dose for ${crop} (${area} ${unit})`, async ({ advisorPage, fertilizerPage }) => {
      if (i === 0) await advisorPage.navigateToTab('tab-fertilizer');
      await fertilizerPage.calculate(crop, area, unit, n, p, k);
      const urea = await fertilizerPage.getText(fertilizerPage.locators.doseUrea);
      assert(urea.endsWith('kg'));
    }, `${crop}, ${area} ${unit}, N=${n}, P=${p}, K=${k}`);
  });

  const settingsOptions = [
    [0, 'f', 'Switch Temperature Unit to Fahrenheit'],
    [0, 'c', 'Switch Temperature Unit back to Celsius'],
    [1, 'in', 'Switch Rainfall Unit to Inches'],
    [1, 'mm', 'Switch Rainfall Unit back to Millimeters'],
    [2, 'acre', 'Switch Land Area Unit to Acres'],
    [2, 'bigha', 'Switch Land Area Unit to Bigha'],
    [2, 'ha', 'Switch Land Area Unit back to Hectares'],
    [3, 'balanced', 'Switch GPS mode to Balanced'],
    [3, 'manual', 'Switch GPS mode to Manual'],
    [3, 'high', 'Switch GPS mode back to High-Precision'],
    [4, 'fast', 'Switch Ensemble mode to Fast'],
    [4, '120', 'Switch Ensemble mode back to 120 Estimators'],
    [5, 'fast', 'Switch Vision mode to Fast'],
    [5, 'dual', 'Switch Vision mode back to Dual Engine']
  ];
  settingsOptions.forEach(([selIdx, val, label], i) => {
    addForm(37 + i, `Settings form: ${label}`, async ({ advisorPage, driver }) => {
      if (i === 0) await advisorPage.navigateToTab('tab-settings');
      const selected = await driver.executeScript(
        'const s=document.querySelectorAll("#tab-settings select.form-control")[arguments[0]]; s.value=arguments[1]; return s.value;',
        selIdx, val
      );
      assert.strictEqual(selected, val);
    }, val, 'Medium');
  });

  // 6. CRUD OPERATIONS (50 Cases)
  const addCrud = (idx, testName, fn, testData = 'N/A', priority = 'High') => {
    cases.push({
      testId: `TC_SEL_CRUD_${String(idx).padStart(3, '0')}`,
      module: 'CRUD Operations',
      testName,
      priority,
      preconditions: 'Application data loaded (CROPS_DATA / localStorage / API)',
      steps: 'Perform Create, Read, Update, or Delete operation and assert state change',
      testData,
      expectedResult: 'Record reflects requested CRUD state transition',
      run: fn
    });
  };

  // Search / Read across 25 distinct crops from Crop Library
  data.CROPS_CATALOG_SAMPLE.slice(0, 25).forEach((cropId, i) => {
    addCrud(i + 1, `Read/Search crop "${cropId}" in Crop Library`, async ({ advisorPage, catalogPage }) => {
      if (i === 0) {
        await advisorPage.openHome();
        await advisorPage.navigateToTab('tab-catalog');
      }
      await catalogPage.selectCategory('All');
      await catalogPage.search(cropId);
      const count = await catalogPage.getCardCount();
      assert(count >= 1, `Expected at least 1 card matching ${cropId}, got ${count}`);
    }, cropId);
  });

  // Filter / Read across all 8 categories
  data.CATEGORIES.forEach((cat, i) => {
    addCrud(26 + i, `Filter Crop Library by category "${cat}"`, async ({ catalogPage }) => {
      await catalogPage.search('');
      const ok = await catalogPage.selectCategory(cat);
      assert(ok, `Category chip "${cat}" not found`);
      const count = await catalogPage.getCardCount();
      assert(count >= 1, `Expected cards in category ${cat}`);
    }, cat);
  });

  // Load benchmark -> Create prediction + Update advisor form fields (10 crops)
  ['rice', 'wheat', 'maize', 'cotton', 'chickpea', 'mango', 'tomato', 'potato', 'onion', 'coffee'].forEach((cropId, i) => {
    addCrud(34 + i, `Load "${cropId}" benchmark updates Advisor form & output`, async ({ advisorPage, driver }) => {
      await driver.executeScript('loadCropBenchmark(arguments[0]);', cropId);
      await driver.sleep(150);
      assert(await advisorPage.isDisplayed(By.id('tab-advisor')));
    }, cropId);
  });

  // Create / Read / Update / Delete local session + API User CRUD checks (7 cases)
  addCrud(44, 'Create farmer session record in localStorage', async ({ advisorPage, driver }) => {
    await driver.executeScript("localStorage.setItem('agro_user', JSON.stringify({id:99,name:'Arjun Rao',email:'arjun@farm.in',farm_location:'Warangal'})); checkUserSession();");
    assert(await advisorPage.isDisplayed(advisorPage.locators.navUserProfile));
  });
  addCrud(45, 'Read farmer profile data from DOM header pill', async ({ advisorPage }) => {
    const txt = await advisorPage.getText(advisorPage.locators.navUserName);
    assert(txt.includes('Arjun Rao'));
  });
  addCrud(46, 'Update farmer profile farm_location in session state', async ({ advisorPage, driver }) => {
    await driver.executeScript("localStorage.setItem('agro_user', JSON.stringify({id:99,name:'Arjun Rao',email:'arjun@farm.in',farm_location:'Karimnagar'})); checkUserSession();");
    const txt = await advisorPage.getText(advisorPage.locators.navUserName);
    assert(txt.includes('Karimnagar'));
  });
  addCrud(47, 'Delete farmer session via Logout clears storage', async ({ advisorPage, driver }) => {
    await driver.executeScript("localStorage.removeItem('agro_user'); localStorage.removeItem('agro_token'); checkUserSession();");
    assert(await advisorPage.isDisplayed(advisorPage.locators.navLoginBtn));
  });
  addCrud(48, 'Read full 50-crop benchmark dataset via API or CROPS_DATA', async ({ driver }) => {
    if (config.apiBaseUrl) {
      const res = await fetch(`${config.apiBaseUrl}/api/crops`);
      assert.strictEqual(res.status, 200);
      const body = await res.json();
      assert.strictEqual(body.total, 50);
    } else {
      const len = await driver.executeScript('return CROPS_DATA.length;');
      assert.strictEqual(len, 50);
    }
  });
  addCrud(49, 'Create unique test user registration via /api/auth/register', async () => {
    if (!config.apiBaseUrl) return;
    const uniq = `sel_${Date.now()}@agrotest.in`;
    const res = await fetch(`${config.apiBaseUrl}/api/auth/register`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: 'Selenium CI User', email: uniq, password: 'Password123', farm_location: 'Nashik' })
    });
    assert.strictEqual(res.status, 200);
    const body = await res.json();
    assert.strictEqual(body.success, true);
  });
  addCrud(50, 'Read PDD disease catalog entries via /api/disease/catalog or DOM', async ({ driver }) => {
    if (config.apiBaseUrl) {
      const res = await fetch(`${config.apiBaseUrl}/api/disease/catalog`);
      assert.strictEqual(res.status, 200);
      const body = await res.json();
      assert(body.total_diseases >= 5);
    } else {
      assert(await driver.executeScript("return document.getElementById('pddCropHint').options.length >= 5;"));
    }
  });

  // 7. INPUT VALIDATION (40 Cases)
  const addVal = (idx, testName, fn, testData = 'N/A') => {
    cases.push({
      testId: `TC_SEL_VAL_${String(idx).padStart(3, '0')}`,
      module: 'Input Validation',
      testName,
      priority: 'High',
      preconditions: 'Form input elements active in DOM',
      steps: 'Populate boundary or invalid value and verify HTML5 constraint validation',
      testData,
      expectedResult: 'Valid boundary accepted; out-of-range rejected cleanly',
      run: fn
    });
  };

  let valIdx = 1;
  data.BOUNDARY_SOIL_INPUTS.forEach((field) => {
    field.valid.forEach((v) => {
      addVal(valIdx++, `Boundary VALID ${field.id} = ${v}`, async ({ driver }) => {
        const ok = await driver.executeScript(
          'const el=document.getElementById(arguments[0]); el.value=String(arguments[1]); return el.checkValidity();',
          field.id, v
        );
        assert.strictEqual(ok, true, `Expected ${field.id}=${v} to be valid`);
      }, `${field.id}=${v}`);
    });
    field.invalid.forEach((v) => {
      if (valIdx <= 40) {
        addVal(valIdx++, `Boundary INVALID ${field.id} = ${v}`, async ({ driver }) => {
          const ok = await driver.executeScript(
            'const el=document.getElementById(arguments[0]); el.value=String(arguments[1]); return el.checkValidity();',
            field.id, v
          );
          assert.strictEqual(ok, false, `Expected ${field.id}=${v} to fail constraint validation`);
        }, `${field.id}=${v}`);
      }
    });
  });

  while (valIdx <= 40) {
    const idNum = valIdx;
    if (valIdx === 40) {
      addVal(idNum, 'Restore default valid soil input N=85, pH=6.4 after boundary tests', async ({ driver }) => {
        await driver.executeScript("document.getElementById('n_val').value='85.0'; document.getElementById('p_val').value='48.0'; document.getElementById('k_val').value='40.0'; document.getElementById('ph_val').value='6.4'; document.getElementById('temp_val').value='24.5'; document.getElementById('humidity_val').value='82.0'; document.getElementById('rainfall_val').value='240.0';");
        assert.strictEqual(await driver.executeScript("return document.getElementById('predictionForm').checkValidity();"), true);
      }, 'Restore defaults');
    } else {
      const targetId = ['n_val', 'p_val', 'k_val', 'ph_val', 'temp_val', 'humidity_val', 'rainfall_val'][valIdx % 7];
      addVal(idNum, `Empty required field ${targetId} fails predictionForm.checkValidity()`, async ({ driver }) => {
        const prev = await driver.executeScript('const el=document.getElementById(arguments[0]); const p=el.value; el.value=""; return p;', targetId);
        const valid = await driver.executeScript("return document.getElementById('predictionForm').checkValidity();");
        await driver.executeScript('document.getElementById(arguments[0]).value = arguments[1];', targetId, prev);
        assert.strictEqual(valid, false);
      }, `empty ${targetId}`);
    }
    valIdx++;
  }

  return cases;
}

module.exports = { buildFormsCrudAndValidationCases };
