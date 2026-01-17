import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate } from 'k6/metrics';

// Custom metrics
const errorRate = new Rate('errors');

// Test configuration
export const options = {
    stages: [
        { duration: '2m', target: 50 },   // Ramp up to 50 users over 2 minutes
        { duration: '3m', target: 100 },  // Ramp up to 100 users
        { duration: '2m', target: 200 },  // Spike to 200 users
        { duration: '3m', target: 200 },  // Maintain 200 users (trigger autoscaling)
        { duration: '2m', target: 300 },  // Final spike
        { duration: '2m', target: 0 },    // Ramp down to 0
    ],
    thresholds: {
        http_req_duration: ['p(95)<3000'],  // 95% of requests must complete below 3s
        http_req_failed: ['rate<0.1'],      // Error rate must be less than 10%
        errors: ['rate<0.1'],               // Custom error rate < 10%
    },
};

// Base URL - set via environment variable or use default
const BASE_URL = __ENV.API_URL || 'http://localhost:8000';

// Test data: Various stock tickers
const tickers = [
    'AAPL', 'TSLA', 'NVDA', 'GOOGL', 'MSFT',
    'AMZN', 'META', 'NFLX', 'AMD', 'INTC',
    'RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS'
];

const forecast_days = [7, 14, 30];

export default function () {
    // Randomly select ticker and forecast period
    const ticker = tickers[Math.floor(Math.random() * tickers.length)];
    const days = forecast_days[Math.floor(Math.random() * forecast_days.length)];

    const payload = JSON.stringify({
        ticker: ticker,
        days_forecast: days
    });

    const params = {
        headers: {
            'Content-Type': 'application/json',
        },
        timeout: '60s',  // Increase timeout for model training
    };

    // Make request to analyze endpoint
    const res = http.post(`${BASE_URL}/analyze`, payload, params);

    // Check response
    const success = check(res, {
        'status is 200': (r) => r.status === 200,
        'response time < 3s': (r) => r.timings.duration < 3000,
        'response has ticker': (r) => {
            try {
                const body = JSON.parse(r.body);
                return body.ticker !== undefined;
            } catch (e) {
                return false;
            }
        },
    });

    errorRate.add(!success);

    // Random think time between requests (0.5-2 seconds)
    sleep(Math.random() * 1.5 + 0.5);
}

// Setup function - runs once before test
export function setup() {
    console.log(`Starting load test against ${BASE_URL}`);
    console.log(`Testing with ${tickers.length} different tickers`);
}

// Teardown function - runs once after test
export function teardown(data) {
    console.log('Load test complete!');
}
