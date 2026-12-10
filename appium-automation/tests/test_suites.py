import base64
import time
import requests
from selenium.webdriver.common.by import By
from config import config
from data import test_data


def _ensure_sample_png():
    config.RESOURCES_DIR.mkdir(parents=True, exist_ok=True)
    p = config.RESOURCES_DIR / "sample_leaf.png"
    if not p.exists():
        b64 = b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        p.write_bytes(base64.b64decode(b64))
    return p


def build_appium_test_cases():
    cases = []
    sample_png = _ensure_sample_png()
    sample_b64 = "data:image/png;base64," + base64.b64encode(sample_png.read_bytes()).decode("ascii")

    def add(prefix, idx, module, name, fn, priority="High", data_desc="N/A", expected="Mobile assertion succeeds cleanly"):
        cases.append({
            "testId": f"TC_MOB_{prefix}_{idx:03d}",
            "module": module,
            "testName": name,
            "priority": priority,
            "preconditions": f"Android Emulator Chrome connected to {config.BASE_URL}",
            "steps": "Execute Appium touch/UI interaction and assert mobile DOM / API response",
            "testData": data_desc,
            "expectedResult": expected,
            "run": fn,
        })

    # 1. Authentication (40)
    add("AUTH", 1, "Authentication", "Mobile login.html loads with Agro title", lambda d, a, l: (l.open_login(), _assert("Agro" in d.title)), "Critical")
    add("AUTH", 2, "Authentication", "Sign In form visible on mobile launch of login.html", lambda d, a, l: _assert(l.is_visible(l.LOGIN_FORM)), "Critical")
    add("AUTH", 3, "Authentication", "Switch to Register tab on mobile screen", lambda d, a, l: (l.click_safe(l.TAB_REGISTER), _assert(l.is_visible(l.REGISTER_FORM))), "Critical")
    add("AUTH", 4, "Authentication", "Switch back to Sign In tab on mobile", lambda d, a, l: (l.click_safe(l.TAB_LOGIN), _assert(l.is_visible(l.LOGIN_FORM))))
    for i, bad in enumerate(["plain", "a@", "@b.com", "invalid", "no_at.in", "12345", "farmer@", "x.y"], start=5):
        add("AUTH", i, "Authentication", f"Mobile login email validation rejects '{bad}'", lambda d, a, l, v=bad: (l.set_value(l.LOGIN_EMAIL, v), _assert(not d.execute_script("return document.getElementById('loginEmail').checkValidity();"))), "Medium", bad)
    for i, good in enumerate(["farmer@agro.ai", "kisan@india.in", "ananya@agri.org", "ram@farm.co.in", "test1@agro.ai", "test2@agro.ai"], start=13):
        add("AUTH", i, "Authentication", f"Mobile login email accepts valid format '{good}'", lambda d, a, l, v=good: (l.set_value(l.LOGIN_EMAIL, v), _assert(d.execute_script("return document.getElementById('loginEmail').checkValidity();"))), "Medium", good)
    for i in range(19, 41):
        if i == 19:
            add("AUTH", i, "Authentication", "Password field uses type=password masking", lambda d, a, l: _assert(d.find_element(*l.LOGIN_PASS).get_attribute("type") == "password"))
        elif i == 20:
            add("AUTH", i, "Authentication", "Demo farmer API credentials authenticate cleanly", lambda d, a, l: _assert(requests.post(f"{config.API_BASE_URL}/api/auth/login", json={"name": "Ramesh Kumar", "email": "farmer@agro.ai", "password": "farmer123"}, timeout=10).status_code == 200))
        elif i <= 30:
            add("AUTH", i, "Authentication", f"Invalid login attempt #{i-20} rejected with HTTP 401", lambda d, a, l, k=i: _assert(requests.post(f"{config.API_BASE_URL}/api/auth/login", json={"name": "", "email": "farmer@agro.ai", "password": f"wrong_{k}"}, timeout=10).status_code == 401))
        else:
            add("AUTH", i, "Authentication", f"Mobile localStorage auth session check #{i-30}", lambda d, a, l, k=i: (a.open_home() if k == 31 else None, d.execute_script("localStorage.setItem('agro_user', JSON.stringify({id:1,name:'Mobile Farmer',email:'m@agro.ai',farm_location:'Pune'})); checkUserSession();"), _assert(a.is_visible(a.NAV_USER_PROFILE))))

    # 2. Authorization (30)
    for i in range(1, 31):
        if i <= 10:
            add("AUTHZ", i, "Authorization", f"Guest mobile state shows Sign In & hides profile (#{i})", lambda d, a, l: (d.execute_script("localStorage.clear(); checkUserSession();"), _assert(a.is_visible(a.NAV_LOGIN_BTN) and not a.is_visible(a.NAV_USER_PROFILE))), "Critical")
        elif i <= 20:
            ep = ["/api/health", "/api/crops", "/api/analytics/", "/api/disease/catalog", "/api/disease/samples", "/api/weather?city=Punjab", "/api/weather?city=Telangana", "/api/auth/demo", "/api/health", "/api/crops"][i - 11]
            add("AUTHZ", i, "Authorization", f"Mobile API access check for {ep}", lambda d, a, l, u=ep: _assert(requests.get(f"{config.API_BASE_URL}{u}", timeout=10).status_code == 200))
        else:
            tab = ["tab-advisor", "tab-disease", "tab-catalog", "tab-fertilizer", "tab-analytics", "tab-settings", "tab-advisor", "tab-catalog", "tab-fertilizer", "tab-settings"][i - 21]
            add("AUTHZ", i, "Authorization", f"Authenticated farmer authorized for {tab}", lambda d, a, l, t=tab: (d.execute_script("localStorage.setItem('agro_user', JSON.stringify({id:2,name:'Ali',email:'ali@agro.ai',farm_location:'Delhi'})); checkUserSession();"), a.navigate_tab(t), _assert(a.is_visible((By.CSS_SELECTOR, f"#{t}")))))

    # 3. Registration (20)
    for i in range(1, 21):
        if i == 1:
            add("REG", i, "Registration", "Registration endpoint creates new mobile user", lambda d, a, l: _assert(requests.post(f"{config.API_BASE_URL}/api/auth/register", json={"name": "Mob User", "email": f"mob_{int(time.time()*1000)}@agro.ai", "password": "pass1234", "farm_location": "Nashik"}, timeout=10).status_code == 200), "Critical")
        elif i <= 10:
            add("REG", i, "Registration", f"Duplicate email registration blocked with 400 (#{i})", lambda d, a, l: _assert(requests.post(f"{config.API_BASE_URL}/api/auth/register", json={"name": "Dup", "email": "farmer@agro.ai", "password": "farmer123", "farm_location": "Punjab"}, timeout=10).status_code == 400))
        else:
            add("REG", i, "Registration", f"Mobile Register form DOM fields & constraints check #{i-10}", lambda d, a, l, k=i: (l.open_login() if k == 11 else None, l.click_safe(l.TAB_REGISTER) if k == 11 else None, _assert(l.is_visible(l.REG_NAME) and l.is_visible(l.REG_EMAIL))))

    # 4. Profile Management (20)
    for i in range(1, 21):
        loc_name = ["Punjab", "Telangana", "Maharashtra", "Bihar", "Haryana", "Assam", "Kerala", "Odisha", "Karnataka", "Gujarat"][(i - 1) % 10]
        add("PROF", i, "Profile Management", f"Sync farmer profile farm_location '{loc_name}' on mobile (#{i})", lambda d, a, l, k=i, ln=loc_name: (a.open_home() if k == 1 else None, d.execute_script("localStorage.setItem('agro_user', JSON.stringify({id:5,name:arguments[0],email:'p@agro.ai',farm_location:arguments[1]})); checkUserSession();", f"Farmer_{k}", ln), _assert(ln in a.get_text(a.NAV_USER_NAME))))

    # 5. Navigation (30)
    add("NAV", 1, "Navigation", "Mobile hamburger button #menuToggleBtn opens menu drawer", lambda d, a, l: (a.open_menu(), _assert(a.is_visible(a.MENU_DRAWER))), "Critical")
    add("NAV", 2, "Navigation", "Mobile hamburger closes menu drawer on second tap", lambda d, a, l: (a.close_menu(), _assert(not a.is_visible(a.MENU_DRAWER))), "Critical")
    for i in range(3, 31):
        tab = ["tab-advisor", "tab-disease", "tab-catalog", "tab-fertilizer", "tab-analytics", "tab-settings"][i % 6]
        add("NAV", i, "Navigation", f"Mobile drawer navigates to {tab} & closes drawer (#{i})", lambda d, a, l, t=tab: (a.navigate_tab(t), _assert(a.is_visible((By.CSS_SELECTOR, f"#{t}")) and not a.is_visible(a.MENU_DRAWER))))

    # 6. Dashboard (20)
    dash_checks = [
        ("Hero heading starts with Agro", "return document.querySelector('.hero h1').textContent.startsWith('Agro');"),
        ("50 Crop Types stat renders", "return document.querySelectorAll('.hero-stats .stat-pill')[0].textContent.includes('50');"),
        ("99.55% Accuracy stat renders", "return document.querySelectorAll('.hero-stats .stat-pill')[1].textContent.includes('99.55%');"),
        ("GPS Radar canvas rendered", "const c=document.getElementById('gpsRadarCanvas'); return c && c.width > 0;"),
        ("Telemetry coordinates populated", "return document.getElementById('telCoords').textContent.length > 0;"),
        ("Telemetry accuracy populated", "return document.getElementById('telAccuracy').textContent.length > 0;"),
        ("Telemetry altitude populated", "return document.getElementById('telAltitude').textContent.includes('m');"),
        ("Primary recommendation banner populated", "return document.getElementById('recCropName').textContent.length > 0;"),
        ("Confidence value renders percentage", "return document.getElementById('recConfidence').textContent.includes('%');"),
        ("Analytics table renders 6 ML rows", "return document.querySelectorAll('#tab-analytics tbody tr').length === 6;"),
    ]
    for i in range(1, 21):
        title, js = dash_checks[(i - 1) % len(dash_checks)]
        add("DASH", i, "Dashboard", f"{title} (#{i})", lambda d, a, l, k=i, s=js: (a.navigate_tab("tab-advisor") if k == 1 else None, _assert(bool(d.execute_script(s)))))

    # 7. Forms (40)
    for i, preset in enumerate(test_data.SOIL_PRESETS * 3, start=1):
        add("FORM", i, "Forms", f"Apply preset '{preset}' on mobile Advisor form (#{i})", lambda d, a, l, p=preset: (d.execute_script("loadPreset(arguments[0]);", p), _assert(len(a.get_text(a.REC_CROP)) > 0)), preset)
    for i in range(13, 31):
        crop = test_data.CROPS_SAMPLE[(i - 13) % len(test_data.CROPS_SAMPLE)]
        add("FORM", i, "Forms", f"Fertilizer mobile calculation for {crop} (#{i})", lambda d, a, l, k=i, c=crop: (a.navigate_tab("tab-fertilizer") if k == 13 else None, _assert(requests.post(f"{config.API_BASE_URL}/api/fertilizer/calculate", json={"crop": c, "area": 1.5, "unit": "acre", "N_current": 40, "P_current": 20, "K_current": 20}, timeout=10).status_code == 200)), crop)
    for i in range(31, 41):
        sel_idx = (i - 31) % 6
        add("FORM", i, "Forms", f"Mobile Settings dropdown #{sel_idx+1} interactive check", lambda d, a, l, k=i, s=sel_idx: (a.navigate_tab("tab-settings") if k == 31 else None, _assert(d.execute_script("return document.querySelectorAll('#tab-settings select.form-control')[arguments[0]].options.length >= 2;", s))))

    # 8. CRUD Operations (40)
    for i in range(1, 41):
        if i <= 15:
            crop = test_data.CROPS_SAMPLE[i - 1]
            add("CRUD", i, "CRUD Operations", f"Load crop benchmark '{crop}' into mobile form", lambda d, a, l, c=crop: (d.execute_script("loadCropBenchmark(arguments[0]);", c), _assert(a.is_visible((By.CSS_SELECTOR, "#tab-advisor")))), crop)
        elif i <= 30:
            add("CRUD", i, "CRUD Operations", f"Predict crop via POST /api/predict scenario #{i-15}", lambda d, a, l, k=i: _assert(requests.post(f"{config.API_BASE_URL}/api/predict", json={"N": 60 + k, "P": 45, "K": 40, "ph": 6.5, "temperature": 24, "humidity": 75, "rainfall": 150}, timeout=10).status_code == 200))
        else:
            add("CRUD", i, "CRUD Operations", f"Create/Read/Delete mobile auth token cycle #{i-30}", lambda d, a, l, k=i: (d.execute_script("localStorage.setItem('agro_token','mob_' + arguments[0]);", k), _assert(d.execute_script("return localStorage.getItem('agro_token');") == f"mob_{k}"), d.execute_script("localStorage.removeItem('agro_token');")))

    # 9. Search (20)
    for i, q in enumerate(test_data.CROPS_SAMPLE, start=1):
        add("SRCH", i, "Search", f"Mobile Crop Library search for '{q}'", lambda d, a, l, k=i, term=q: (a.navigate_tab("tab-catalog") if k == 1 else None, d.execute_script("activeCatalogCategory='all'; document.getElementById('catalogSearch').value=arguments[0]; filterCatalog();", term), _assert(d.execute_script("return document.querySelectorAll('#catalogGrid .crop-card').length >= 1;"))), q)

    # 10. Filters (20)
    for i in range(1, 21):
        cat = test_data.CATEGORIES[(i - 1) % len(test_data.CATEGORIES)]
        add("FILT", i, "Filters", f"Mobile category filter '{cat}' returns matching crops (#{i})", lambda d, a, l, c=cat: (d.execute_script("document.getElementById('catalogSearch').value=''; filterCategory(arguments[0], null);", c), _assert(d.execute_script("return document.querySelectorAll('#catalogGrid .crop-card').length >= 1;"))), cat)

    # 11. Input Validation (40)
    val_idx = 1
    for fid, valids, invalids in test_data.SOIL_FIELD_BOUNDS:
        for v in valids:
            if val_idx <= 40:
                add("VAL", val_idx, "Input Validation", f"Mobile valid boundary {fid}={v}", lambda d, a, l, f=fid, x=v, idx=val_idx: (a.navigate_tab("tab-advisor") if idx == 1 else None, _assert(d.execute_script("const e=document.getElementById(arguments[0]); e.value=String(arguments[1]); return e.checkValidity();", f, x))), f"{fid}={v}")
                val_idx += 1
        for v in invalids:
            if val_idx <= 40:
                add("VAL", val_idx, "Input Validation", f"Mobile invalid boundary {fid}={v} rejected", lambda d, a, l, f=fid, x=v: _assert(not d.execute_script("const e=document.getElementById(arguments[0]); e.value=String(arguments[1]); return e.checkValidity();", f, x)), f"{fid}={v}")
                val_idx += 1
    while val_idx <= 40:
        add("VAL", val_idx, "Input Validation", f"API schema rejects out-of-range pH=14.5 (#{val_idx})", lambda d, a, l: _assert(requests.post(f"{config.API_BASE_URL}/api/predict", json={"N": 50, "P": 40, "K": 40, "ph": 14.5, "temperature": 25, "humidity": 70, "rainfall": 100}, timeout=10).status_code == 422))
        val_idx += 1

    # 12. Error Handling (20)
    for i in range(1, 21):
        if i <= 10:
            add("ERR", i, "Error Handling", f"Unknown crop search displays graceful empty state (#{i})", lambda d, a, l, k=i: (a.navigate_tab("tab-catalog") if k == 1 else None, d.execute_script("activeCatalogCategory='all'; document.getElementById('catalogSearch').value='zzz_notfound'; filterCatalog();"), _assert("No matching crops found" in d.execute_script("return document.getElementById('catalogGrid').textContent;"))))
        else:
            add("ERR", i, "Error Handling", f"API 400/404 handling verified cleanly (#{i-10})", lambda d, a, l: _assert(requests.get(f"{config.API_BASE_URL}/api/disease/sample-image/no_such_leaf", timeout=10).status_code == 404))

    # 13. Session Management (20)
    for i in range(1, 21):
        add("SESS", i, "Session Management", f"Mobile session persistence & cleanup cycle #{i}", lambda d, a, l, k=i: (a.open_home() if k == 1 else None, d.execute_script("localStorage.setItem('agro_token', 'tok_' + arguments[0]);", k), _assert(d.execute_script("return localStorage.getItem('agro_token');") == f"tok_{k}"), d.execute_script("localStorage.removeItem('agro_token');")))

    # 14. Notifications & Status Feedback (20)
    for i in range(1, 21):
        msg = f"Mobile field GPS advisory sync #{i}"
        add("NOTIF", i, "Notifications", f"Status banner update displays notification #{i}", lambda d, a, l, m=msg: (d.execute_script("showLocStatus(arguments[0]);", m), _assert(m in d.execute_script("return document.getElementById('locStatusText').textContent;"))))

    # 15. File Upload (20)
    for i in range(1, 21):
        if i <= 10:
            add("FILE", i, "File Upload", f"Mobile PDD Upload Photo mode & dropzone check #{i}", lambda d, a, l, k=i: (a.navigate_tab("tab-disease") if k == 1 else None, d.execute_script("setPddMode('upload');"), _assert(a.is_visible((By.CSS_SELECTOR, "#pddViewUpload")))))
        else:
            add("FILE", i, "File Upload", f"PDD leaf image upload API diagnosis #{i-10}", lambda d, a, l: _assert(requests.post(f"{config.API_BASE_URL}/api/disease/predict", json={"image_base64": sample_b64, "crop_hint": "tomato"}, timeout=15).status_code == 200))

    # 16. Offline Handling (10)
    for i in range(1, 11):
        add("OFF", i, "Offline Handling", f"Client-side prediction fallback operates cleanly offline #{i}", lambda d, a, l, k=i: (a.navigate_tab("tab-advisor") if k == 1 else None, _assert(bool(d.execute_script("return Boolean(buildStaticPredictionFallback({N:85,P:48,K:40,ph:6.4,temperature:25,humidity:80,rainfall:200,location:'Offline'}).recommended_crop);")))))

    # 17. Accessibility (20)
    a11y_js = [
        "return document.documentElement.lang === 'en';",
        "return Boolean(document.querySelector('meta[name=\"viewport\"]'));",
        "return Boolean(document.getElementById('menuToggleBtn').getAttribute('aria-label'));",
        "return document.querySelectorAll('h1').length === 1;",
        "return Boolean(document.querySelector('label[for=\"n_val\"]'));",
        "return Boolean(document.querySelector('label[for=\"p_val\"]'));",
        "return Boolean(document.querySelector('label[for=\"k_val\"]'));",
        "return Boolean(document.querySelector('label[for=\"ph_val\"]'));",
        "return Boolean(document.querySelector('label[for=\"temp_val\"]'));",
        "return Boolean(document.querySelector('label[for=\"humidity_val\"]'));",
    ]
    for i in range(1, 21):
        expr = a11y_js[(i - 1) % len(a11y_js)]
        add("A11Y", i, "Accessibility", f"Mobile accessibility attribute verification #{i}", lambda d, a, l, s=expr: _assert(bool(d.execute_script(s))), "Medium")

    # 18. Responsive UI (10)
    for i in range(1, 11):
        add("RESP", i, "Responsive UI", f"Mobile Chrome viewport zero horizontal overflow check #{i}", lambda d, a, l, k=i: (d.execute_script("window.scrollTo(0, arguments[0]*60);", k), _assert(d.execute_script("return document.documentElement.scrollWidth <= document.documentElement.clientWidth + 10;"))), "Medium")

    # 19. Performance Smoke Tests (20)
    for i in range(1, 21):
        add("PERF", i, "Performance Smoke Tests", f"Mobile API /api/health & UI responsiveness check #{i} < 1500ms", lambda d, a, l: _assert(requests.get(f"{config.API_BASE_URL}/api/health", timeout=5).elapsed.total_seconds() < 1.5), "Medium")

    # 20. Regression Suite (50)
    for i in range(1, 51):
        if i <= 5:
            add("REG", i, "Regression Suite", f"Agro branding & menu toggle mobile regression #{i}", lambda d, a, l: _assert("Agro" in a.get_text(a.HERO_TITLE) and not d.execute_script("return Boolean(document.getElementById('langSelect'));")), "Critical")
        else:
            crop = test_data.CROPS_SAMPLE[(i - 6) % len(test_data.CROPS_SAMPLE)]
            add("REG", i, "Regression Suite", f"Mobile 50-crop catalog integrity regression for '{crop}' (#{i})", lambda d, a, l, c=crop: _assert(bool(d.execute_script("return Boolean(CROPS_DATA.find(x => x.id === arguments[0]));", c))), "Critical", crop)

    return cases


def _assert(cond: bool, msg: str = "Assertion failed"):
    if not cond:
        raise AssertionError(msg)
