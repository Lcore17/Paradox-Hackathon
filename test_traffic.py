import requests
import time
import random
import threading

BASE_URL = "http://localhost:8000"

# Normal user behaviors
def simulate_normal_traffic():
    while True:
        try:
            # Random normal endpoints
            endpoints = [
                f"/api/user?id={random.randint(1, 100)}",
                "/api/profile",
            ]

            headers = {"Authorization": f"Bearer token_{random.randint(1000,9999)}"}
            requests.get(BASE_URL + random.choice(endpoints), headers=headers)

            # Payment occasionally
            if random.random() > 0.8:
                payload = {"amount": round(random.uniform(10.0, 500.0), 2), "account_id": f"acc_{random.randint(1,100)}"}
                requests.post(BASE_URL + "/api/payment", json=payload, headers=headers)

            time.sleep(random.uniform(0.1, 1.0))
        except Exception as e:
            pass

# Attack behaviors
def simulate_sql_injection():
    malicious_payloads = [
        "1 OR 1=1",
        "admin' --",
        "DROP TABLE users;",
        "1; SELECT * FROM pg_tables"
    ]
    while True:
        try:
            payload = random.choice(malicious_payloads)
            print(f"[*] Sending SQLi Attack: {payload}")
            requests.get(f"{BASE_URL}/api/user?id={payload}")
            time.sleep(random.randint(10, 30))
        except:
            pass

def simulate_ddos():
    while True:
        try:
            print("[*] Launching DDoS Burst...")
            for _ in range(200):
                requests.get(BASE_URL + "/api/profile")
            time.sleep(random.randint(20, 40))
        except:
            pass

def simulate_shadow_api():
    while True:
        try:
            print("[*] Probing Shadow API (/api/debug)...")
            requests.get(BASE_URL + "/api/debug")
            time.sleep(random.randint(15, 45))
        except:
            pass

if __name__ == "__main__":
    print("Starting autonomous test traffic generator...")
    print("Ensure the backend and Redis are running!")

    threads = []

    # Start normal traffic threads
    for _ in range(3):
        t = threading.Thread(target=simulate_normal_traffic, daemon=True)
        t.start()
        threads.append(t)

    # Start attacker threads
    t_sqli = threading.Thread(target=simulate_sql_injection, daemon=True)
    t_sqli.start()
    threads.append(t_sqli)

    t_ddos = threading.Thread(target=simulate_ddos, daemon=True)
    t_ddos.start()
    threads.append(t_ddos)

    t_shadow = threading.Thread(target=simulate_shadow_api, daemon=True)
    t_shadow.start()
    threads.append(t_shadow)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping traffic generator.")
