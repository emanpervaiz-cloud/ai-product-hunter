import os
import json
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("N8N_API_KEY")
BASE_URL = os.getenv("N8N_BASE_URL", "https://n8n.srv826531.hstgr.cloud/api/v1")
WORKFLOW_FILE = "product-hunter-workflow.json"

HEADERS = {
    "X-N8N-API-KEY": API_KEY,
    "Content-Type": "application/json"
}

async def get_workflow_id(name):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/workflows", headers=HEADERS)
        if response.status_code == 200:
            workflows = response.json().get("data", [])
            matches = [wf for wf in workflows if wf["name"] == name]
            if len(matches) > 1:
                print(f"⚠️ Warning: Found {len(matches)} workflows named '{name}'. Using the latest one (ID: {matches[0]['id']}).")
            if matches:
                return matches[0]["id"]
        return None

async def upload_workflow():
    if not os.path.exists(WORKFLOW_FILE):
        print(f"❌ Error: {WORKFLOW_FILE} not found.")
        return

    with open(WORKFLOW_FILE, "r", encoding="utf-8") as f:
        workflow_data = json.load(f)

    # Clean metadata that causes 400 errors in n8n API
    # 'tags' is read-only in the public API update endpoint
    allowed_props = ["name", "nodes", "connections", "settings", "staticData", "meta", "pinData"]
    cleaned_data = {k: v for k, v in workflow_data.items() if k in allowed_props}

    wf_id = await get_workflow_id(workflow_data["name"])
    
    async with httpx.AsyncClient() as client:
        if wf_id:
            print(f"🔄 Updating existing workflow (ID: {wf_id})...")
            response = await client.put(f"{BASE_URL}/workflows/{wf_id}", headers=HEADERS, json=cleaned_data)
        else:
            print("🆕 Creating new workflow...")
            response = await client.post(f"{BASE_URL}/workflows", headers=HEADERS, json=cleaned_data)

        if response.status_code in [200, 201]:
            print(f"✅ Workflow '{workflow_data['name']}' synced successfully!")
            return response.json().get("id") or wf_id
        else:
            print(f"❌ Sync failed: {response.status_code} - {response.text}")
            return None

async def check_executions(wf_id):
    if not wf_id:
        print("❌ Cannot check executions without a valid Workflow ID.")
        return

    print(f"📊 Fetching latest executions for ID: {wf_id}...")
    async with httpx.AsyncClient() as client:
        # GET /executions?workflowId={id}&limit=5
        response = await client.get(f"{BASE_URL}/executions?workflowId={wf_id}&limit=5", headers=HEADERS)
        if response.status_code == 200:
            executions = response.json().get("data", [])
            if not executions:
                print("ℹ️ No executions found yet.")
                return

            print(f"\n{'Status':<15} | {'Started At':<25} | {'Error'}")
            print("-" * 80)
            for exe in executions:
                status = exe.get("status", "unknown").upper()
                started = exe.get("startedAt", "N/A")
                error = exe.get("error", "None")
                print(f"{status:<15} | {started:<25} | {error}")
        else:
            print(f"❌ Failed to fetch executions: {response.status_code}")

import asyncio
if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description="n8n Workflow Manager")
    parser.add_argument("--history", action="store_true", help="Only check history")
    parser.add_argument("--sync", action="store_true", help="Only sync workflow")
    args = parser.parse_args()

async def activate_workflow(wf_id):
    if not wf_id: return
    print(f"⚡ Attempting to Activate workflow (ID: {wf_id})...")
    async with httpx.AsyncClient() as client:
        # Some n8n versions require the full workflow data to be sent with active: True
        # or use a specific POST /workflows/{id}/activate endpoint if available.
        # We will try the most common Public API method first.
        response = await client.post(f"{BASE_URL}/workflows/{wf_id}/activate", headers=HEADERS)
        if response.status_code == 200:
            print("✅ Workflow is now ACTIVE via /activate endpoint!")
            return
        
        # Fallback: Try updating the active property via PUT
        response = await client.put(f"{BASE_URL}/workflows/{wf_id}", headers=HEADERS, json={"active": True})
        if response.status_code == 200:
            print("✅ Workflow is now ACTIVE via PUT update!")
        else:
            print(f"❌ Activation failed (Status {response.status_code}): {response.text}")

async def main():
    # Get ID first
    with open(WORKFLOW_FILE, "r", encoding="utf-8") as f:
        workflow_name = json.load(f)["name"]
    
    wf_id = await get_workflow_id(workflow_name)

    if args.history:
        await check_executions(wf_id)
    elif args.sync:
        wf_id = await upload_workflow()
        await activate_workflow(wf_id)
    else:
        # Default: Sync then check
        wf_id = await upload_workflow()
        await activate_workflow(wf_id)
        print("\n" + "="*30)
        await check_executions(wf_id)

if __name__ == "__main__":
    asyncio.run(main())
