# Load Test Performance Report

## Test Configuration
- Tool: Locust
- Virtual users: 10
- Spawn rate: 2 users/second
- Duration: 30 seconds
- Endpoint: POST /orders/
- Scope: API order-creation performance

## Results

| Metric | Baseline | Optimized |
|---|---:|---:|
| Total Requests | 172 | 185 |
| Failures | 0 | 0 |
| Average Response Time | 73 ms | 5 ms |
| Median Response Time | 70 ms | 5 ms |
| Maximum Response Time | 197 ms | 102 ms |
| Throughput | 6.00 req/s | 6.40 req/s |

## Analysis
- Average response time reduced by approximately 93 percent.
- Throughput improved by approximately 6.7 percent.
- Both tests completed with zero failures.
- Publisher optimization reuses RabbitMQ connections and channels per thread.

## Limitation
This benchmark measures API order-creation response performance, not complete end-to-end worker pipeline throughput.

## Conclusion
The optimized publisher configuration reduced API response latency and slightly improved request throughput under the tested workload.
