import concurrent.futures
import json
import os
import random
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from http.cookiejar import CookieJar
from dotenv import load_dotenv

load_dotenv()

AUTH_URL = os.getenv(
    "LOAD_TEST_AUTH_URL",
    "http://136.69.174.216:5001"
)
ENTER_DATA_URL = os.getenv(
    "LOAD_TEST_ENTER_URL",
    "http://136.69.174.216:5002"
)

TOTAL_REQUESTS = int(os.getenv("LOAD_TEST_REQUESTS", "100"))
WORKERS = int(os.getenv("LOAD_TEST_WORKERS", "10"))

username = os.environ.get("LOAD_TEST_USERNAME")
password = os.environ.get("LOAD_TEST_PASSWORD")

if not username or not password:
    raise SystemExit(
        "Set LOAD_TEST_USERNAME and LOAD_TEST_PASSWORD in .env."
    )


def timed_request(opener, request):
    start = time.perf_counter()

    try:
        with opener.open(request, timeout=20) as response:
            body = response.read()
            return response.status, time.perf_counter() - start, body

    except urllib.error.HTTPError as error:
        body = error.read()
        return error.code, time.perf_counter() - start, body

    except Exception as error:
        return (
            f"CONNECTION_ERROR:{type(error).__name__}",
            time.perf_counter() - start,
            b""
        )


def send_transaction(_):
    # Each transaction gets its own cookie jar and login session.
    cookie_jar = CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cookie_jar)
    )

    transaction_start = time.perf_counter()

    # 1. Log in.
    login_payload = json.dumps({
        "username": username,
        "password": password
    }).encode("utf-8")

    login_request = urllib.request.Request(
        f"{AUTH_URL}/login",
        data=login_payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    login_status, login_time, _ = timed_request(
        opener, login_request
    )

    if login_status != 200:
        return {
            "login": login_status,
            "enter": "SKIPPED",
            "submit": "SKIPPED",
            "login_time": login_time,
            "enter_time": 0,
            "submit_time": 0,
            "total_time": time.perf_counter() - transaction_start
        }

    # 2. Open Enter Data.
    # This lets its middleware verify the JWT and create the user cookie.
    enter_request = urllib.request.Request(
        f"{ENTER_DATA_URL}/",
        method="GET"
    )

    enter_status, enter_time, _ = timed_request(
        opener, enter_request
    )

    if enter_status != 200:
        return {
            "login": login_status,
            "enter": enter_status,
            "submit": "SKIPPED",
            "login_time": login_time,
            "enter_time": enter_time,
            "submit_time": 0,
            "total_time": time.perf_counter() - transaction_start
        }

    # 3. Submit a height record.
    height = random.randint(150, 200)

    form_data = urllib.parse.urlencode({
        "height": height
    }).encode("utf-8")

    submit_request = urllib.request.Request(
        f"{ENTER_DATA_URL}/submit-height",
        data=form_data,
        headers={
            "Content-Type": "application/x-www-form-urlencoded"
        },
        method="POST"
    )

    submit_status, submit_time, _ = timed_request(
        opener, submit_request
    )

    return {
        "login": login_status,
        "enter": enter_status,
        "submit": submit_status,
        "login_time": login_time,
        "enter_time": enter_time,
        "submit_time": submit_time,
        "total_time": time.perf_counter() - transaction_start
    }


print("Starting combined login and Enter Data load test")
print(f"Transactions: {TOTAL_REQUESTS}")
print(f"Concurrent workers: {WORKERS}")
print(f"Auth URL: {AUTH_URL}")
print(f"Enter Data URL: {ENTER_DATA_URL}")

start = time.perf_counter()

with concurrent.futures.ThreadPoolExecutor(
    max_workers=WORKERS
) as executor:
    results = list(
        executor.map(send_transaction, range(TOTAL_REQUESTS))
    )

duration = time.perf_counter() - start

login_statuses = Counter(r["login"] for r in results)
enter_statuses = Counter(r["enter"] for r in results)
submit_statuses = Counter(r["submit"] for r in results)

successful = sum(
    1 for r in results
    if r["login"] == 200
    and r["enter"] == 200
    and r["submit"] == 200
)

login_times = [r["login_time"] * 1000 for r in results]
enter_times = [
    r["enter_time"] * 1000 for r in results
    if r["enter_time"] > 0
]
submit_times = [
    r["submit_time"] * 1000 for r in results
    if r["submit_time"] > 0
]
total_times = [r["total_time"] * 1000 for r in results]


def print_latency(label, values):
    if not values:
        print(f"{label}: No completed requests")
        return

    print(f"{label} average: {statistics.mean(values):.2f} ms")
    print(f"{label} median: {statistics.median(values):.2f} ms")
    print(
        f"{label} P95: "
        f"{sorted(values)[int(0.95 * (len(values) - 1))]:.2f} ms"
    )


print("\n--- Combined Load Test Results ---")
print(f"Total transactions: {TOTAL_REQUESTS}")
print(f"Successful transactions: {successful}")
print(f"Failed transactions: {TOTAL_REQUESTS - successful}")
print(f"Duration: {duration:.2f} seconds")
print(f"Throughput: {TOTAL_REQUESTS / duration:.2f} transactions/second")

print(f"\nLogin statuses: {dict(login_statuses)}")
print(f"Enter Data statuses: {dict(enter_statuses)}")
print(f"Submission statuses: {dict(submit_statuses)}")

print("\n--- Response Times ---")
print_latency("Login", login_times)
print_latency("Enter Data", enter_times)
print_latency("Height submission", submit_times)
print_latency("Complete transaction", total_times)
