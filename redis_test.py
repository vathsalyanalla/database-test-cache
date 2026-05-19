"""Test an Upstash Redis cache from Python.

Before running:
1. Sign up at https://upstash.com/
2. Create a Redis database.
3. Copy the host, port, and password into your .env file.
"""

import os
import sys
from datetime import datetime, timezone

import redis
from dotenv import load_dotenv
from redis.exceptions import AuthenticationError, ConnectionError, RedisError, TimeoutError


def get_bool_env(name, default=False):
    """Convert common string environment values to a boolean."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y"}


def create_redis_client():
    """Create a Redis client configured for Upstash TLS connections."""
    host = os.getenv("UPSTASH_REDIS_HOST")
    port = int(os.getenv("UPSTASH_REDIS_PORT", "6379"))
    password = os.getenv("UPSTASH_REDIS_PASSWORD")
    use_ssl = get_bool_env("UPSTASH_REDIS_SSL", True)

    if not host or not password:
        print("Missing Upstash Redis settings.")
        print("Please set UPSTASH_REDIS_HOST and UPSTASH_REDIS_PASSWORD in .env.")
        sys.exit(1)

    return redis.Redis(
        host=host,
        port=port,
        password=password,
        ssl=use_ssl,
        decode_responses=True,
        socket_connect_timeout=10,
        socket_timeout=10,
    )


def main():
    """Connect to Redis, write a test value, read it back, then show TTL."""
    load_dotenv()
    client = create_redis_client()

    test_key = "collab-platform:test-cache"
    test_value = f"Redis test passed at {datetime.now(timezone.utc).isoformat()}"

    try:
        pong = client.ping()
        print(f"Connected to Upstash Redis: {pong}")

        client.set(name=test_key, value=test_value, ex=300)
        cached_value = client.get(test_key)
        ttl_seconds = client.ttl(test_key)

        print(f"Stored key: {test_key}")
        print(f"Stored value: {cached_value}")
        print(f"TTL seconds: {ttl_seconds}")

        if cached_value == test_value:
            print("Redis cache test successful.")
        else:
            print("Redis cache test failed: fetched value did not match.")
            sys.exit(1)

    except AuthenticationError:
        print("Authentication failed. Check your Upstash Redis password/token.")
        sys.exit(1)
    except (ConnectionError, TimeoutError) as error:
        print("Could not connect to Upstash Redis.")
        print(f"Reason: {error}")
        sys.exit(1)
    except RedisError as error:
        print("Redis command failed.")
        print(f"Reason: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
