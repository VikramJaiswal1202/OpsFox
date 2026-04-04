import subprocess
import time
import urllib.request
import json
import sys

print("Starting server...")
proc = subprocess.Popen([sys.executable, "webhook_server.py"])
time.sleep(4)

print("Sending request...")
url = "http://localhost:8080/webhook/pr"
data = {
    "commit_id": "abc1234",
    "service_name": "backend-api",
    "diff": "- timeout = 5.0\n+ timeout = 0.1"
}
req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})

try:
    resp = urllib.request.urlopen(req)
    print("Response Code:", resp.getcode())
    print("Response Body:", resp.read().decode('utf-8'))
except Exception as e:
    print("ERROR:", e)

proc.terminate()
print("Killed server.")
