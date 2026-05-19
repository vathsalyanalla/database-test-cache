# Upstash Redis Python Test

This file explains how to test a free Upstash Redis cache with Python.

## 1. Create Upstash Redis

1. Sign up at [Upstash](https://upstash.com/).
2. Create a new Redis database.
3. Choose the free plan.
4. Copy these values from the database details page:
   - Host
   - Port
   - Password or token

## 2. Configure Environment Variables

Copy `.env.example` to `.env` if you have not already:

```powershell
Copy-Item .env.example .env
```

Add your Upstash values:

```text
UPSTASH_REDIS_HOST=default
UPSTASH_REDIS_PORT=6379
UPSTASH_REDIS_PASSWORD=gQAAAAAAAfuZAAIgcDJjYzMxOWU0ZDdiNjA0YjJlYjQwZGRhMGFkNzRlZTY0Y
UPSTASH_REDIS_SSL=true
```
rediss://default:gQAAAAAAAfuZAAIgcDJjYzMxOWU0ZDdiNjA0YjJlYjQwZGRhMGFkNzRlZTY0Yg@pretty-weevil-129945.upstash.io:6379

Do not commit your real `.env` file.

## 3. Install Dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 4. Run the Redis Test

```powershell
python redis_test.py
```

Expected output:

```text
Connected to Upstash Redis: True
Stored key: collab-platform:test-cache
Stored value: Redis test passed at 2026-05-19T...
TTL seconds: 300
Redis cache test successful.
```

## What the Script Tests

- Connects to Upstash Redis using TLS.
- Sends a `PING` command.
- Stores a test key with a 5-minute TTL.
- Reads the key back.
- Confirms the stored and fetched values match.

