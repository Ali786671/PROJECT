const config = require('../config/config');
const logger = require('../utils/logger');

async function verifyAsset(url) {
  const res = await fetch(url, { method: 'GET' });
  const text = await res.text();
  if (!res.ok) {
    throw new Error(`Asset check failed for ${url}: HTTP ${res.status}`);
  }
  if (!text || text.trim().length < 20) {
    throw new Error(`Asset ${url} returned unexpectedly empty content (${text.length} bytes)`);
  }
  return { url, status: res.status, bytes: text.length };
}

async function runVerification() {
  const base = config.baseUrl;
  logger.info(`Verifying live deployment at BASE_URL=${base}`);
  const targets = [
    `${base}`,
    `${base}index.html`,
    `${base}login.html`,
    `${base}css/styles.css`,
    `${base}js/app.js`,
    `${base}data/crops.js`,
    `${base}data/translations.js`
  ];

  const results = [];
  for (const url of targets) {
    const r = await verifyAsset(url);
    logger.info(`OK [${r.status}] ${r.url} (${r.bytes} bytes)`);
    results.push(r);
  }

  const indexRes = await fetch(`${base}index.html`);
  const indexHtml = await indexRes.text();
  if (!indexHtml.includes('Agro') || !indexHtml.includes('menuToggleBtn')) {
    throw new Error('Deployed index.html is missing expected Agro branding or #menuToggleBtn.');
  }

  logger.info(`Deployment verification PASSED for all ${results.length} live endpoints/assets.`);
  return results;
}

if (require.main === module) {
  runVerification()
    .then(() => process.exit(0))
    .catch((err) => {
      logger.error(`Deployment verification FAILED: ${err.message}`);
      process.exit(1);
    });
}

module.exports = { runVerification };
