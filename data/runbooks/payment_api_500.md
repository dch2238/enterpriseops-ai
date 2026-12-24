# Runbook: Payment API HTTP 500 Errors

## Symptom
Elevated HTTP 500 responses from `payment-api` with `QueuePool limit` or `upstream read timeout`.

## Diagnosis
1. Check PostgreSQL connection pool utilization and slow queries.
2. Check upstream `stripe-gateway` latency and error rate.

## Remediation (Requires Human Approval)
- Increase DB pool `max_size` temporarily if active queries are healthy.
- Fail over or rate-limit retries if `stripe-gateway` is degraded.