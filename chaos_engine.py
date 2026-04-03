import argparse
import subprocess
import os

def run_cmd(cmd):
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error executing command:\n{result.stderr}")
    else:
        print(f"Success:\n{result.stdout}")

def main():
    parser = argparse.ArgumentParser(description="Chaos Engine for SRE Lab")
    parser.add_argument("--burn-cpu", action="store_true", help="Burn CPU in backend-api using stress")
    parser.add_argument("--latency", action="store_true", help="Add 2000ms latency to backend container network")
    parser.add_argument("--error-spike", action="store_true", help="Modify .env to force 50% 5xx errors in frontend and restart frontend")
    
    args = parser.parse_args()
    
    if args.burn_cpu:
        print("Injecting CPU chaos in backend-api...")
        # Get container ID for backend-api
        result = subprocess.run("docker compose ps -q backend-api", shell=True, capture_output=True, text=True)
        container_id = result.stdout.strip()
        if container_id:
            # We run it detached (-d) so it continues in the background for 60s
            run_cmd(f"docker exec -d {container_id} stress -c 4 -t 60")
        else:
            print("backend-api container not found. Is docker-compose up running?")
            
    if args.latency:
        print("Adding 2000ms latency to backend-api...")
        result = subprocess.run("docker compose ps -q backend-api", shell=True, capture_output=True, text=True)
        container_id = result.stdout.strip()
        if container_id:
            # Note: This requires cap_add: [NET_ADMIN] which we added to docker-compose.yml
            # Try to delete old qdisc first if it exists, to make it idempotent
            run_cmd(f"docker exec {container_id} tc qdisc del dev eth0 root 2> /dev/null || true")
            run_cmd(f"docker exec {container_id} tc qdisc add dev eth0 root netem delay 2000ms")
        else:
            print("backend-api container not found.")
            
    if args.error_spike:
        print("Spiking errors on frontend (50% failure rate)...")
        # Update .env
        env_file = ".env"
        if os.path.exists(env_file):
            with open(env_file, "r") as f:
                lines = f.readlines()
        else:
            lines = []
            
        with open(env_file, "w") as f:
            for line in lines:
                if not line.startswith("FORCE_ERROR"):
                    f.write(line)
            f.write("FORCE_ERROR=true\n")
            
        print("Restarting frontend to pick up FORCE_ERROR=true...")
        # Note: --no-deps ensures only frontend is restarted
        # Since it's an env var update via .env file, up -d recreate is required.
        run_cmd("docker compose up -d frontend")

if __name__ == "__main__":
    main()
