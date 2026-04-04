import subprocess
import time
import urllib.request
import sys
import os

print("Starting frontend server...")
env = os.environ.copy()
proc = subprocess.Popen([sys.executable, "app.py"], env=env)
time.sleep(4)

print("Sending request to frontend...")
url = "http://localhost:5000/"

try:
    resp = urllib.request.urlopen(url)
    print("Response Code:", resp.getcode())
    html = resp.read().decode('utf-8')
    print("Response Body Snippet:", html[:500])
    if "healthy" in html:
        print("TEST PASSED: Connection healthy!")
    else:
        print("TEST FAILED: Not healthy!")
except Exception as e:
    print("ERROR:", e)

proc.terminate()
print("Killed frontend server.")
