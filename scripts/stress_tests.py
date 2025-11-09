from concurrent.futures import ThreadPoolExecutor, as_completed

import os
import random
import requests
import time

fqdn = os.getenv("APP_FQDN", "http://localhost:8000")


def send_request(request_id):
    """Send a single request with random delay"""
    delay = random.uniform(1, 30)
    time.sleep(delay)

    try:
        r = requests.get(f"{fqdn}/")
        print(
            f"Request {request_id}: Status {r.status_code} (after {delay:.2f}s delay)"
        )
        return r.status_code
    except Exception as e:
        print(f"Request {request_id}: Error - {e}")
        return None


with ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(send_request, i + 1) for i in range(40)]
    for future in as_completed(futures):
        future.result()
