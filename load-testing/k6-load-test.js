import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = (__ENV.BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const SCENARIO = __ENV.SCENARIO || 'baseline';

const scenariosByMode = {
  baseline: {
    baseline_100vu: {
      executor: 'constant-vus',
      vus: 100,
      duration: __ENV.DURATION || '60s',
    },
  },
  stress: {
    stress_stages: {
      executor: 'ramping-vus',
      startVUs: 50,
      stages: [
        { duration: '10s', target: 200 },
        { duration: '15s', target: 500 },
        { duration: '10s', target: 1000 },
        { duration: '10s', target: 0 },
      ],
    },
  },
  spike: {
    spike_stages: {
      executor: 'ramping-vus',
      startVUs: 50,
      stages: [
        { duration: '10s', target: 50 },
        { duration: '5s', target: 500 },
        { duration: '15s', target: 500 },
        { duration: '10s', target: 50 },
      ],
    },
  },
  endurance: {
    endurance_100vu: {
      executor: 'constant-vus',
      vus: 100,
      duration: __ENV.ENDURANCE_DURATION || '30m',
    },
  },
};

export const options = {
  scenarios: scenariosByMode[SCENARIO] || scenariosByMode.baseline,
  thresholds: {
    http_req_failed: ['rate<0.02'],
    http_req_duration: ['p(95)<1500'],
  },
};

export default function () {
  const r1 = http.get(`${BASE_URL}/api/health`);
  check(r1, { 'health 200': (r) => r.status === 200 });

  const r2 = http.get(`${BASE_URL}/api/crops`);
  check(r2, { 'crops 200': (r) => r.status === 200 });

  const r3 = http.post(
    `${BASE_URL}/api/predict`,
    JSON.stringify({ N: 85, P: 48, K: 40, ph: 6.4, temperature: 24.5, humidity: 82, rainfall: 240 }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(r3, { 'predict 200': (r) => r.status === 200 });

  const r4 = http.post(
    `${BASE_URL}/api/fertilizer/calculate`,
    JSON.stringify({ crop: 'rice', area: 2.0, unit: 'acre', N_current: 40, P_current: 20, K_current: 20 }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(r4, { 'fertilizer 200': (r) => r.status === 200 });

  sleep(0.1);
}
