with open("frontend/js/app.js", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update filterCatalog to match across all multilingual names
old_search_block = """  const filtered = CROPS_DATA.filter(c => {
    const nameMatch = c.name.toLowerCase().includes(q) || 
                     (c.hindi && c.hindi.includes(q)) || 
                     (c.telugu && c.telugu.includes(q)) ||
                     (c.season && c.season.toLowerCase().includes(q)) ||
                     (c.soil && c.soil.toLowerCase().includes(q));
    const catMatch = cat === 'all' || 
                     c.category.toLowerCase().includes(cat) ||
                     (cat === 'cash crop' && (c.category.toLowerCase().includes('cash') || c.category.toLowerCase().includes('commercial')));
    return (!q || nameMatch) && catMatch;
  });"""

new_search_block = """  const filtered = CROPS_DATA.filter(c => {
    let nameMatch = c.name.toLowerCase().includes(q) || 
                    (c.season && c.season.toLowerCase().includes(q)) || 
                    (c.soil && c.soil.toLowerCase().includes(q));
    if (!nameMatch && c.names) {
      nameMatch = Object.values(c.names).some(val => val && val.toLowerCase().includes(q));
    }
    const catMatch = cat === 'all' || 
                     c.category.toLowerCase().includes(cat) || 
                     (cat === 'cash crop' && (c.category.toLowerCase().includes('cash') || c.category.toLowerCase().includes('commercial')));
    return (!q || nameMatch) && catMatch;
  });"""

if old_search_block in content:
    content = content.replace(old_search_block, new_search_block)
    print("Updated filterCatalog successfully!")
else:
    print("Warning: old_search_block not found in content!")

# 2. Update renderCatalogCards to show localizedName for current selected language
old_card_names = """    // Choose name based on current language
    let localizedName = c.name;
    if (currentLang === 'hi' && c.hindi) localizedName = `${c.hindi} (${c.name})`;
    if (currentLang === 'te' && c.telugu) localizedName = `${c.telugu} (${c.name})`;"""

new_card_names = """    // Choose name based on current language
    let localizedName = c.name;
    if (c.names && c.names[currentLang]) {
      localizedName = currentLang === 'en' ? c.name : `${c.names[currentLang]} (${c.name})`;
    } else if (currentLang === 'hi' && c.hindi) {
      localizedName = `${c.hindi} (${c.name})`;
    } else if (currentLang === 'te' && c.telugu) {
      localizedName = `${c.telugu} (${c.name})`;
    }"""

if old_card_names in content:
    content = content.replace(old_card_names, new_card_names)
    print("Updated renderCatalogCards successfully!")
else:
    print("Warning: old_card_names not found in content!")

# 3. Update initFertilizerCalculator to show localized crop names
old_fert = """function initFertilizerCalculator() {
  const cropSelect = document.getElementById('fertCropSelect');
  if (cropSelect && typeof CROPS_DATA !== 'undefined') {
    cropSelect.innerHTML = '';
    CROPS_DATA.forEach(c => {
      const opt = document.createElement('option');
      opt.value = c.id;
      opt.textContent = `${c.name} (${c.category})`;
      cropSelect.appendChild(opt);
    });
  }
}"""

new_fert = """function initFertilizerCalculator() {
  const cropSelect = document.getElementById('fertCropSelect');
  if (cropSelect && typeof CROPS_DATA !== 'undefined') {
    const prevVal = cropSelect.value;
    cropSelect.innerHTML = '';
    CROPS_DATA.forEach(c => {
      const opt = document.createElement('option');
      opt.value = c.id;
      let label = c.name;
      if (c.names && c.names[currentLang] && currentLang !== 'en') {
        label = `${c.names[currentLang]} (${c.name})`;
      } else if (currentLang === 'hi' && c.hindi) {
        label = `${c.hindi} (${c.name})`;
      } else if (currentLang === 'te' && c.telugu) {
        label = `${c.telugu} (${c.name})`;
      }
      opt.textContent = `${label} - ${c.category}`;
      cropSelect.appendChild(opt);
    });
    if (prevVal) cropSelect.value = prevVal;
  }
}"""

if old_fert in content:
    content = content.replace(old_fert, new_fert)
    print("Updated initFertilizerCalculator successfully!")
else:
    print("Warning: old_fert not found in content!")

with open("frontend/js/app.js", "w", encoding="utf-8") as f:
    f.write(content)
