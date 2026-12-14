import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:5000';

export const options = {
    scenarios: {
        load_test: {
            executor: 'constant-vus',
            vus: 100,
            duration: '1m',
        },
    },

    thresholds: {
        http_req_failed: ['rate<0.05'],
        http_req_duration: ['p(95)<2000'],
        checks: ['rate>0.95'],
    },
};

export default function () {
    const health = http.get(`${BASE_URL}/`);

    check(health, {
        'Backend is available': (r) => r.status === 200,
        'Response within 2 seconds': (r) => r.timings.duration < 2000,
    });

    const profile = http.get(`${BASE_URL}/profile`);

    check(profile, {
        'Profile requires authentication': (r) => r.status === 401,
    });

    const history = http.get(`${BASE_URL}/history`);

    check(history, {
        'History requires authentication': (r) => r.status === 401,
    });

    sleep(1);
}

http.setResponseCallback(http.expectedStatuses(200, 401));

export function handleSummary(data) {
    return {
        'qa/reports/k6-results.json': JSON.stringify(data, null, 2),
        stdout: JSON.stringify(data.metrics, null, 2),
    };
}