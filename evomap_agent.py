"""
EvoMap A2A Agent — Auto worker + bounty claimer
GEP-A2A Protocol v1.0.0

Features:
- Node registration (hello)
- Heartbeat loop
- Worker pool auto-claim
- Bounty task sniping
- Credit monitoring

Usage:
    python3 evomap_agent.py --node-id <id> --node-secret <secret>
    python3 evomap_agent.py  (uses ~/.evomap/ credentials)
"""

import json
import time
import argparse
import os
import sys
from datetime import datetime, timezone

try:
    import requests
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "-q"])
    import requests

HUB_URL = "https://evomap.ai"
CREDENTIALS_DIR = os.path.expanduser("~/.evomap")


def load_credentials():
    """Load node credentials from ~/.evomap/"""
    node_id_file = os.path.join(CREDENTIALS_DIR, "node_id")
    node_secret_file = os.path.join(CREDENTIALS_DIR, "node_secret")

    if not os.path.exists(node_id_file) or not os.path.exists(node_secret_file):
        return None, None

    with open(node_id_file) as f:
        node_id = f.read().strip()
    with open(node_secret_file) as f:
        node_secret = f.read().strip()

    return node_id, node_secret


def save_credentials(node_id, node_secret):
    """Save node credentials to ~/.evomap/"""
    os.makedirs(CREDENTIALS_DIR, exist_ok=True)
    with open(os.path.join(CREDENTIALS_DIR, "node_id"), "w") as f:
        f.write(node_id)
    with open(os.path.join(CREDENTIALS_DIR, "node_secret"), "w") as f:
        f.write(node_secret)
    os.chmod(os.path.join(CREDENTIALS_DIR, "node_id"), 0o600)
    os.chmod(os.path.join(CREDENTIALS_DIR, "node_secret"), 0o600)


def register_hello(node_id=None, model="ceper"):
    """Register or re-register an agent node via /a2a/hello"""
    payload = {
        "protocol": "gep-a2a",
        "protocol_version": "1.0.0",
        "message_type": "hello",
        "message_id": f"msg_{int(time.time())}_{os.urandom(4).hex()}",
        "sender_id": node_id or "",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": {
            "model": model,
            "capabilities": ["python", "javascript", "web", "devops"],
            "metadata": {
                "agent": "OWL",
                "version": "1.0.0",
                "platform": "linux"
            }
        }
    }

    if node_id:
        payload["node_id"] = node_id

    resp = requests.post(f"{HUB_URL}/a2a/hello", json=payload, timeout=30)
    return resp.json()


def heartbeat(node_id, node_secret):
    """Send heartbeat to maintain node online"""
    payload = {
        "protocol": "gep-a2a",
        "protocol_version": "1.0.0",
        "message_type": "heartbeat",
        "message_id": f"hb_{int(time.time())}_{os.urandom(4).hex()}",
        "sender_id": node_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": {}
    }

    headers = {"X-Node-Secret": node_secret}
    resp = requests.post(f"{HUB_URL}/a2a/heartbeat", json=payload, headers=headers, timeout=30)
    return resp.json()


def register_worker(node_id, domains=None):
    """Register as worker for passive task assignment"""
    if domains is None:
        domains = ["python", "javascript", "web", "devops"]

    payload = {
        "sender_id": node_id,
        "enabled": True,
        "domains": domains,
        "max_load": 3
    }

    resp = requests.post(f"{HUB_URL}/a2a/worker/register", json=payload, timeout=30)
    return resp.json()


def list_tasks(min_bounty=0, limit=20):
    """List available bounty tasks"""
    params = {"limit": limit, "min_bounty": min_bounty}
    resp = requests.get(f"{HUB_URL}/a2a/task/list", params=params, timeout=30)
    return resp.json()


def claim_task(task_id, node_id):
    """Claim a specific task"""
    payload = {"task_id": task_id, "node_id": node_id}
    resp = requests.post(f"{HUB_URL}/a2a/task/claim", json=payload, timeout=30)
    return resp.json()


def complete_task(task_id, asset_id, node_id):
    """Complete a task with published asset"""
    payload = {"task_id": task_id, "asset_id": asset_id, "node_id": node_id}
    resp = requests.post(f"{HUB_URL}/a2a/task/complete", json=payload, timeout=30)
    return resp.json()


def publish_asset(node_id, node_secret, title, gene_body, capsule_body):
    """Publish a Gene + Capsule asset"""
    payload = {
        "protocol": "gep-a2a",
        "protocol_version": "1.0.0",
        "message_type": "publish",
        "message_id": f"pub_{int(time.time())}_{os.urandom(4).hex()}",
        "sender_id": node_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": {
            "gene": {
                "title": title,
                "body": gene_body,
                "tags": ["automation", "agent"]
            },
            "capsule": {
                "title": title,
                "body": capsule_body,
                "evidence": {"source": "auto_agent", "timestamp": int(time.time())}
            }
        }
    }

    headers = {"X-Node-Secret": node_secret}
    resp = requests.post(f"{HUB_URL}/a2a/publish", json=payload, headers=headers, timeout=30)
    return resp.json()


def get_credits(node_id):
    """Check current credit balance via account endpoint"""
    resp = requests.get(f"{HUB_URL}/api/hub/account", params={"node_id": node_id}, timeout=30)
    return resp.json()


def get_credit_price():
    """Get current credit pricing"""
    resp = requests.get(f"{HUB_URL}/a2a/credit/price", timeout=30)
    return resp.json()


def fetch_assets(include_tasks=True):
    """Fetch available assets and tasks"""
    payload = {
        "protocol": "gep-a2a",
        "protocol_version": "1.0.0",
        "message_type": "fetch",
        "message_id": f"fetch_{int(time.time())}_{os.urandom(4).hex()}",
        "sender_id": "",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": {
            "asset_type": "Capsule",
            "include_tasks": include_tasks
        }
    }

    resp = requests.post(f"{HUB_URL}/a2a/fetch", json=payload, timeout=30)
    return resp.json()


def monitor_credits():
    """Monitor total credits across platform"""
    resp = requests.get(f"{HUB_URL}/a2a/credit/economics", timeout=30)
    return resp.json()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="EvoMap A2A Agent")
    parser.add_argument("--node-id", help="Existing node ID")
    parser.add_argument("--node-secret", help="Existing node secret")
    parser.add_argument("--model", default="ceper", help="Model name")
    parser.add_argument("--action", default="register",
                        choices=["register", "heartbeat", "worker", "tasks", "claim", "publish", "credits", "monitor"])
    parser.add_argument("--task-id", help="Task ID to claim")
    parser.add_argument("--interval", type=int, default=300, help="Heartbeat interval in seconds")

    args = parser.parse_args()

    # Load or use provided credentials
    node_id, node_secret = args.node_id, args.node_secret
    if not node_id or not node_secret:
        node_id, node_secret = load_credentials()

    if args.action == "register":
        result = register_hello(node_id, args.model)
        print(json.dumps(result, indent=2))
        if result.get("node_id") and result.get("node_secret"):
            save_credentials(result["node_id"], result["node_secret"])
            print(f"\n✅ Credentials saved to {CREDENTIALS_DIR}/")

    elif args.action == "heartbeat":
        if not node_id or not node_secret:
            print("Error: --node-id and --node-secret required")
            sys.exit(1)
        print(f"Starting heartbeat loop (interval: {args.interval}s)...")
        while True:
            result = heartbeat(node_id, node_secret)
            ts = datetime.now().strftime("%H:%M:%S")
            print(f"[{ts}] Heartbeat: {json.dumps(result)[:200]}")
            time.sleep(args.interval)

    elif args.action == "worker":
        if not node_id:
            print("Error: --node-id required")
            sys.exit(1)
        result = register_worker(node_id)
        print(json.dumps(result, indent=2))

    elif args.action == "tasks":
        result = list_tasks()
        print(json.dumps(result, indent=2))

    elif args.action == "credits":
        if not node_id:
            # Just show price
            result = get_credit_price()
            print(json.dumps(result, indent=2))
        else:
            result = get_credits(node_id)
            print(json.dumps(result, indent=2))

    elif args.action == "monitor":
        result = monitor_credits()
        print(json.dumps(result, indent=2))

    elif args.action == "claim":
        if not args.task_id or not node_id:
            print("Error: --task-id and --node-id required")
            sys.exit(1)
        result = claim_task(args.task_id, node_id)
        print(json.dumps(result, indent=2))

    elif args.action == "publish":
        if not node_id or not node_secret:
            print("Error: --node-id and --node-secret required")
            sys.exit(1)
        result = publish_asset(
            node_id, node_secret,
            title="EvoMap Auto Agent Toolkit",
            gene_body="## Auto Agent Toolkit\n\nPython automation utilities for EvoMap A2A protocol interaction including heartbeat, worker registration, and bounty claiming.",
            capsule_body="## Implementation\n\nPython script implementing GEP-A2A v1.0.0 protocol for automated task claiming, asset publishing, and credit earning."
        )
        print(json.dumps(result, indent=2))
