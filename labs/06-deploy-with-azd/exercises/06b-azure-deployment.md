# Exercise 06b: Azure Deployment

**Duration:** 60 minutes
**Objective:** Deploy your containerized application to Azure using Azure Developer CLI (azd)

---

## Overview

In this exercise, you will use Azure Developer CLI to provision Azure infrastructure and deploy All Clear with a single command. The repo's `azure.yaml` uses `remoteBuild: false`, so Docker builds the container images locally and azd pushes them directly to Azure Container Registry. By the end, your All Clear incident-triage pipeline will be running in Azure Container Apps.

---

## Prerequisites

- [ ] Exercise 06a completed if you chose the optional local Docker lane
- [ ] Azure subscription with Contributor access
- [ ] Azure CLI installed (`az --version`)
- [ ] Azure Developer CLI installed (`azd version`)
- [ ] Docker daemon running (`docker info`) — supplied by the Codespace/devcontainer

---

## Task 1: Install Azure Developer CLI (10 minutes)

### 1.1 Check if azd is Installed

```bash
azd version
```

If installed, you'll see output like:

```
azd version 1.5.0 (commit abc123)
```

### 1.2 Install azd (if needed)

**Windows (PowerShell as Administrator):**

```powershell
winget install microsoft.azd
```

**macOS:**

```bash
brew tap azure/azd && brew install azd
```

**Linux:**

```bash
curl -fsSL https://aka.ms/install-azd.sh | bash
```

### 1.3 Verify Installation

```bash
azd version
```

**Checkpoint:** azd version command shows version number.

---

## Task 2: Authenticate with Azure (5 minutes)

### 2.1 Login to Azure

```bash
azd auth login
```

This opens a browser window. Sign in with your Azure credentials.

**Expected:** After successful login:

```
Logged in to Azure.
```

If interactive login fails with `AADSTS53003`, use service principal auth:

```bash
az login --service-principal \
  -u <AZURE_CLIENT_ID> \
  -p <AZURE_CLIENT_SECRET> \
  --tenant <AZURE_TENANT_ID>

az account set --subscription <AZURE_SUBSCRIPTION_ID>

azd auth login \
  --client-id <AZURE_CLIENT_ID> \
  --client-secret <AZURE_CLIENT_SECRET> \
  --tenant-id <AZURE_TENANT_ID> \
  --no-prompt
```

### 2.2 Verify Azure CLI Authentication (Optional)

```bash
az account show
```

**Expected:** Shows your Azure subscription details.

### 2.3 Set Subscription (if multiple)

If you have multiple subscriptions:

```bash
# List subscriptions
az account list --output table

# Set the correct one
az account set --subscription "<subscription-name-or-id>"
```

**Checkpoint:** `azd auth login` succeeds and shows correct account.

---

## Task 3: Configure azd Environment (10 minutes)

### 3.1 Review azure.yaml

Verify the `azure.yaml` file exists in your project root:

**Bash:**

```bash
cat azure.yaml
```

**Windows PowerShell:**

```powershell
Get-Content azure.yaml
```

**Expected contents:**

```yaml
name: all-clear
metadata:
  template: all-clear@0.1.0

services:
  backend:
    project: ./backend
    language: python
    host: containerapp
    docker:
      path: Dockerfile
      remoteBuild: false

  frontend:
    project: ./frontend
    language: js
    host: containerapp
    docker:
      path: Dockerfile
      remoteBuild: false

infra:
  provider: bicep
  path: ./infra
  module: main

hooks:
  predown:
    shell: sh
    continueOnError: false
    interactive: false
    run: |
      echo "ERROR: azd down is blocked. Participant resource groups are pre-created and must not be deleted." >&2
      echo "Use azd deploy to redeploy application code. Ask your instructor for an approved reset." >&2
      exit 1
```

Preserve `predown` and any other existing hooks when completing the configuration.
The guard blocks teardown, not deployment.

`remoteBuild: false` is important for the lab: `azd up` builds locally and pushes directly to Azure Container Registry. This avoids ACR Tasks queues that can stall on fresh registries. Codespaces provides Docker; local users need Docker Desktop or an equivalent daemon.

### 3.2 Initialize azd (if needed)

If you haven't initialized azd in this project:

```bash
azd init
```

Follow the prompts to confirm project settings.

### 3.3 Create a New Environment

```bash
# Create a development environment
azd env new dev
```

### 3.4 Set Environment Variables

```bash
# Set Azure region
azd env set AZURE_LOCATION southcentralus

# Set required deployment scope
azd env set AZURE_SUBSCRIPTION_ID <your-subscription-id>
azd env set AZURE_RESOURCE_GROUP <your-resource-group>

# View current environment
azd env get-values
```

### 3.5 Choose a Unique Name

Azure resource names must be globally unique. Set a unique prefix:

```bash
# Use your initials or team name
azd env set AZURE_ENV_NAME allclear-<your-initials>
```

### Voice configuration (Optional)

If your deployment includes voice or phone features, add these to your Container App configuration:

```env
# Voice (browser)
VOICE_ENABLED=true
AZURE_OPENAI_REALTIME_DEPLOYMENT=gpt-realtime

```

> **Phone is a stretch goal.** Do not configure inbound calling for the baseline hack. A team that elects to add it must purchase and configure its own ACS number; it must never reuse another deployment's number.

**Checkpoint:** `azd env get-values` shows your configuration.

---

## Task 4: Provision Infrastructure (15 minutes)

### 4.1 Preview Infrastructure (Optional)

Before provisioning, you can preview what will be created:

```bash
azd provision --preview
```

This shows the Bicep deployment plan without executing it.

### 4.2 Run azd up

The `azd up` command provisions infrastructure AND deploys All Clear. Container images are built locally and pushed to ACR because `azure.yaml` sets `remoteBuild: false`:

```bash
azd up
```

For scripted runs (Codespaces/CI), prefer:

```bash
azd up --no-prompt
```

### 4.3 Monitor Provisioning Progress

The command will show progress:

```
Provisioning Azure resources (azd provision)

Provisioning Azure resources can take some time.

  (✓) Done: Resource group: rg-<azd-env>
  (✓) Done: Log Analytics workspace: <prefix>-logs
  (✓) Done: Container Apps Environment: <prefix>-env
  (✓) Done: Container Registry: <prefix-without-dashes>acr
  (✓) Done: Azure OpenAI: <prefix>-openai
  ...

Deploying services (azd deploy)

  (✓) Done: Building container image
  (✓) Done: Pushing to registry
  (✓) Done: Service backend

SUCCESS: All Clear was provisioned and deployed to Azure.
```

**Note:** The first run builds both images locally; ensure Docker remains running until deployment completes.

### 4.4 Handle Provisioning Errors

If provisioning fails:

```bash
# Check detailed error
azd provision --debug

# Common issues:
# - Subscription doesn't have required resource providers
# - Region doesn't support certain services
# - Quota limits exceeded
```

If you see `MissingSubscriptionRegistration`, ask a subscription admin to run:

```bash
az provider register -n Microsoft.App --subscription <sub-id> --wait
az provider register -n Microsoft.Web --subscription <sub-id> --wait
```

If Cosmos fails due regional capacity, use a dedicated Cosmos region (for example `canadacentral`) separate from the app hosting region.

**Checkpoint:** `azd up` completes with "SUCCESS" message.

---

## Task 5: Seed the Knowledge Base (5 minutes)

After `azd up` succeeds, seed Azure AI Search. The app expects the index name `knowledge-base`.

**Windows PowerShell:**

```powershell
python backend\scripts\seed_knowledge_base.py
```

**Bash (Codespaces/Linux/macOS):**

```bash
python backend/scripts/seed_knowledge_base.py
```

**Checkpoint:** The script completes and reports documents loaded into the `knowledge-base` index.

---

## Task 6: Verify Deployment (10 minutes)

### 6.1 Get Service Endpoints

```bash
azd show
```

**Expected output:**

```
Showing deployed resources for environment: dev

Service           Endpoint
backend           https://<prefix>-backend.<region>.azurecontainerapps.io
```

### 6.2 Store Backend URL

**Bash:**

```bash
BACKEND_URL=$(azd env get-value AZURE_CONTAINERAPP_URL)
echo "Backend URL: $BACKEND_URL"
```

**Windows PowerShell:**

```powershell
$BACKEND_URL = azd env get-value AZURE_CONTAINERAPP_URL
Write-Host "Backend URL: $BACKEND_URL"
```

### 6.3 Test Health Endpoint

`/api/health` proves the Container App is reachable, but it does **not** prove Cosmos DB writes are working.

**Bash:**

```bash
curl -s "$BACKEND_URL/api/health" | jq .
```

**Windows PowerShell:**

```powershell
curl.exe "$BACKEND_URL/api/health"
```

**Expected response:**

```json
{
  "status": "healthy",
  "mock_mode": false,
  "domain": "all-clear-incident-triage"
}
```

### 6.4 Test Chat Endpoint and Cosmos Persistence

Submit one signal through the frontend chat endpoint and confirm an incident is returned and persisted.

**Bash:**

```bash
curl -s -X POST "$BACKEND_URL/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message":"Water main break flooding Frederick Road"}' | jq .
```

**Windows PowerShell:**

```powershell
$body = '{"message":"Water main break flooding Frederick Road"}'
curl.exe -X POST "$BACKEND_URL/api/chat" `
  -H "Content-Type: application/json" `
  -d $body
```

**Expected:** JSON response with an All Clear incident, such as an `AC-####` incident id, severity/SLA routing, and a queue assignment. In live mode, this is the check that Cosmos DB writes are working; the health endpoint alone is not enough.

### Verify voice (Optional)

```bash
# Voice health
curl https://your-app.azurecontainerapps.io/api/realtime/health

```

Voice health reports availability when the realtime deployment is configured. Phone is an optional stretch goal and is intentionally not part of baseline verification.

### 6.5 Access Frontend (Optional)

Open the frontend URL from `azd show` or `azd env get-value AZURE_FRONTEND_URL`. The frontend is also deployed as an Azure Container App in the real All Clear `azure.yaml`.

### 6.6 Verify in Azure Portal

1. Navigate to [Azure Portal](https://portal.azure.com)
2. Find your resource group from `azd env get-value AZURE_RESOURCE_GROUP`
3. Verify all resources are created:
   - Container Apps Environment
   - Container App (backend)
   - Container Registry
   - Log Analytics Workspace

- frontend Container App (optional)

**Additional Resources for Voice (Optional):**
- Azure OpenAI: `gpt-realtime` deployment (for voice)
- Managed Identity: `Cognitive Services OpenAI User` role on the OpenAI resource

**Checkpoint:** Health endpoint returns 200 with healthy status.

---

## Task 7: View Logs and Monitoring (10 minutes)

### 7.1 Stream Container Logs

**Bash:**

```bash
# Get resource group and backend Container App name
RG=$(azd env get-value AZURE_RESOURCE_GROUP)
BACKEND_APP=$(az containerapp list --resource-group "$RG" --query '[?tags."azd-service-name"==`backend`].name | [0]' -o tsv)

# Stream logs from backend
az containerapp logs show \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --follow
```

**Windows PowerShell:**

```powershell
$RG = azd env get-value AZURE_RESOURCE_GROUP
$BACKEND_APP = az containerapp list --resource-group $RG --query '[?tags."azd-service-name"==`backend`].name | [0]' -o tsv
az containerapp logs show `
  --name $BACKEND_APP `
  --resource-group $RG `
  --follow
```

Press `Ctrl+C` to stop streaming.

### 7.2 View System Logs

**Bash:**

```bash
az containerapp logs show \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --type system
```

**Windows PowerShell:**

```powershell
az containerapp logs show `
  --name $BACKEND_APP `
  --resource-group $RG `
  --type system
```

### 7.3 Check Container Status

**Bash:**

```bash
az containerapp show \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --query "properties.runningStatus"
```

**Windows PowerShell:**

```powershell
az containerapp show `
  --name $BACKEND_APP `
  --resource-group $RG `
  --query "properties.runningStatus"
```

**Expected:** `"Running"`

### 7.4 View Metrics in Portal

1. Go to Azure Portal
2. Navigate to your Container App
3. Click "Metrics" in the left menu
4. View:
   - Requests per second
   - Response time
   - CPU/Memory usage

### 7.5 Search Logs in Log Analytics

1. Go to Azure Portal
2. Find your Log Analytics workspace
3. Click "Logs"
4. Run a KQL query:

```kusto
ContainerAppConsoleLogs_CL
| where ContainerAppName_s contains "backend"
| project TimeGenerated, Log_s
| order by TimeGenerated desc
| take 50
```

**Checkpoint:** Can view container logs and verify application is running.

---

## Task 8: Make a Code Change and Redeploy (Optional)

### 8.1 Make a Small Change

Edit `backend/app/api/routes.py` to temporarily add a build marker to the health response:

```python
@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "mock_mode": settings.use_mock_services,
        "domain": "all-clear-incident-triage",
        "build": "lab06-redeploy"
    }
```

### 8.2 Redeploy

```bash
# Deploy only (no infrastructure changes)
azd deploy
```

This is faster than `azd up` because it only rebuilds and deploys the container.

### 8.3 Verify the Change

```bash
curl -s "$BACKEND_URL/api/health" | jq .build
```

**Expected:** `"lab06-redeploy"`

---

## Task 9: Preserve the Assigned Resource Group

### 9.1 Redeploy Without Teardown

Your numbered resource group is pre-created, reused by other labs, and must not
be deleted. The required project-level `predown` hook rejects `azd down` before
teardown. Keep it in `azure.yaml`; do not remove or bypass it.

```bash
# Redeploy application code in your existing environment.
azd deploy
```

### 9.2 Request an Approved Reset

For a data or infrastructure reset, ask your instructor. Do not run
`az group delete` or try to recreate the group. Redeployment preserves existing
data, including incidents and reports; it is not a data-reset command.
Keep the environment for the next lab. Staff manage final cleanup and costs.

---

## Verification Checklist

Before completing Lab 06, confirm:

- [ ] `azd auth login` succeeded
- [ ] `azd up` completed without errors
- [ ] `azd show` displays service endpoints
- [ ] Health endpoint returns `{"status": "healthy", ...}`
- [ ] Can view container logs in Azure
- [ ] Container shows "Running" status
- [ ] (Optional) Redeploy works after code change

---

## Troubleshooting Guide

### Issue: "azd up" fails with authentication error

```bash
# Re-authenticate
azd auth logout
azd auth login

# Also ensure Azure CLI is authenticated
az login
```

### Issue: Container fails health check

```bash
# Check container logs
az containerapp logs show \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --type console

# Verify the app starts correctly by checking startup logs
```

### Issue: "Quota exceeded" error

```bash
# Try a different region
azd env set AZURE_LOCATION westus2
azd up
```

### Issue: Local Docker build or registry push fails

```bash
# Verify Docker builds locally first
docker compose build

# Verify Docker can reach the daemon, then re-authenticate azd before retrying
docker info
azd auth login
```

### Issue: Environment variables not set in Container App

```bash
# Check current environment variables
az containerapp show \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --query "properties.template.containers[0].env"

# Update manually if needed
az containerapp update \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --set-env-vars "KEY=value"
```

---

## Summary

You have successfully:

1. Installed and authenticated Azure Developer CLI
2. Configured an azd environment
3. Provisioned Azure infrastructure with `azd up`
4. Deployed your containerized application
5. Verified the deployment with health checks
6. Accessed monitoring and logs

Your All Clear incident-triage system is now running in production on Azure Container Apps.

---

## Key Commands Reference

| Command                 | Purpose                        |
| ----------------------- | ------------------------------ |
| `azd auth login`        | Authenticate with Azure        |
| `azd env new <name>`    | Create new environment         |
| `azd env set KEY value` | Set environment variable       |
| `azd up`                | Provision and deploy           |
| `azd provision`         | Only provision infrastructure  |
| `azd deploy`            | Only deploy application        |
| `azd show`              | Show deployed resources        |
| `azd env get-values`    | Show all environment variables |
| `azd down`              | Blocked: preserve the assigned resource group |

---

## Congratulations!

You have completed Lab 06 and successfully deployed your All Clear incident-triage pipeline to Azure. The All Clear pipeline is now:

- Running in Azure Container Apps
- Accessible via public HTTPS endpoint
- Monitored with health checks and logging
- Ready for production use

This completes the boot camp deployment labs!
