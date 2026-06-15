import time
import random
import requests

API_URL = "http://127.0.0.1:8000/api"
SERVERS = ["Naga-Core-Router", "Libmanan-Branch-Server", "Cloud-Backup-NAS"]

print("🚀 Background MSP Automated Monitoring Agent Started...")

while True:
    for server in SERVERS:
        # Simulate realistic system metric fluctuations
        cpu = random.randint(10, 100)
        memory = random.randint(30, 90)
        status = "Online" if cpu < 90 else "Warning"
        
        try:
            # Update server vital metrics in the database
            requests.post(f"{API_URL}/servers/update", json={
                "name": server, "cpu": cpu, "memory": memory, "status": status
            })
            
            # AUTOMATION TRIGGER: If server is under critical load, automatically log a ticket
            if cpu > 85:
                desc = f"System Event: High resource load ({cpu}% CPU) detected on {server}."
                requests.post(f"{API_URL}/tickets/create", json={
                    "description": desc, "priority": "High"
                })
                print(f"⚠️ Alert dispatched: Incident ticket created for {server}.")
                
        except requests.exceptions.ConnectionError:
            print("❌ Backend API is currently offline. Ensure main.py is actively running.")
            
    time.sleep(4)  # Runs validation sweeps every 4 seconds