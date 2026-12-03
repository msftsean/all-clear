# 🚀 Lab 06 - Deploy with azd

| 📋 Attribute         | Value            |
| -------------------- | ---------------- |
| ⏱️ **Duration**      | 90 minutes       |
| 📊 **Difficulty**    | ⭐⭐⭐ Advanced  |
| 🎯 **Prerequisites** | None required for the All Clear workshop (deeper labs optional) |

**Revision:** 2 | **Resource safety:** 🛡️ Assigned groups retained | **Reset:** Redeploy or instructor assistance

---

> 🚀 **Event path (required):** use the facilitator's already-running backend
> and verify its health, then move to Lab 08. If you are explicitly assigned
> an Azure subscription and Docker time, the individual `azd up` deployment
> below is an **optional deep dive**. Use the [Azure preflight](../../docs/event-readiness/AZURE_PREFLIGHT.md)
> for the shared-backend fallback and stop conditions.

## 📈 Progress Tracker

```
Lab Progress: [░░░░░░░░░░] 0% - Not Started

Checkpoints:
□ Step 1: Verify the shared backend URL (required event path)
□ Step 2: Prepare local Docker builds (optional deep dive)
□ Step 3: Test Locally with Docker Compose (optional)
□ Step 4: Install and Configure azd (optional deep dive)
□ Step 5: Initialize azd Environment (optional deep dive)
□ Step 6: Deploy with azd up (optional deep dive)
□ Step 7: Seed the knowledge base (optional deep dive)
□ Step 8: Verify Deployment and Cosmos persistence (optional deep dive)
□ Step 9: View Logs and Monitoring (optional deep dive)
□ Step 10: Preserve the assigned resource group (optional deep dive)
```

---

## 🎯 Learning Objectives

By the end of this lab, you will be able to:

1. 🐳 **Deploy containerized All Clear with local Docker** - Build locally and push directly to Azure Container Registry
2. ☁️ **Deploy with azd up** - Use Azure Developer CLI to provision infrastructure and deploy All Clear in a single command
3. 📊 **Configure monitoring and health checks** - Set up All Clear health monitoring and view logs in Azure

---

## 🤔 What is Azure Developer CLI (azd)?

**Azure Developer CLI (azd)** is a developer-centric command-line tool that accelerates the time it takes to get All Clear running in Azure. It provides:

### 🌟 Key Benefits

| ✨ Feature                    | 📝 Description                                                |
| ----------------------------- | ------------------------------------------------------------- |
| **Single Command Deployment** | `azd up` provisions infrastructure AND deploys your code      |
| **Template-Based**            | Uses `azure.yaml` to define All Clear service structure        |
| **Infrastructure as Code**    | Integrates with Bicep/Terraform for repeatable infrastructure |
| **Environment Management**    | Manage multiple environments (dev, staging, prod)             |
| **CI/CD Pipeline Generation** | Auto-generate GitHub Actions or Azure DevOps pipelines        |

### 🏗️ How azd Works

```
+------------------+     +------------------+     +------------------+
|   azure.yaml     |     |   azd provision  |     |   Azure          |
|   (App Config)   | --> |   (Create Infra) | --> |   Resources      |
+------------------+     +------------------+     +------------------+
                                                          |
+------------------+     +------------------+              |
|   azd deploy     |     |   Container App  |              |
|   (Push Code)    | --> |   Running        | <------------+
+------------------+     +------------------+
```

### 📄 The azure.yaml File

The `azure.yaml` file describes All Clear to azd:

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

Keep the required `predown` hook and any other existing hooks when editing the
configuration. It blocks teardown, not deployment.

This tells azd:

- 📦 What services make up All Clear
- 🐍 What language/runtime each service uses
- 🏠 How to host each service (backend and frontend on Azure Container Apps)
- 🏗️ Where to find infrastructure definitions
- 🏭 To build locally and push directly to Azure Container Registry (`remoteBuild: false`)

---

## 🏗️ Architecture Overview

In this lab, you will deploy the All Clear incident-triage system to Azure:

```
+------------------+     +------------------+     +------------------+
|   Source Code    |     |   azd up         |     |   Azure          |
|   in repo        | --> |   (Provision +   | --> |   Container Apps |
|                  |     |    Deploy)       |     |   + AI Services  |
+------------------+     +------------------+     +------------------+
         |                                                 |
         v                                                 v
+------------------+                             +------------------+
|   Backend :8000  |                             |   /api/health    |
|   Frontend :3000 |                             |   Monitoring     |
+------------------+                             +------------------+
```

### ☁️ Azure Resources Created

| 🔧 Resource                       | 📝 Purpose                       |
| --------------------------------- | -------------------------------- |
| 📦 **Container Apps Environment** | Hosts backend and frontend Container Apps |
| 🗄️ **Azure Container Registry**   | Stores your Docker images        |
| 🤖 **Azure OpenAI**               | QueryAgent and ActionAgent model inference |
| 🔍 **Azure AI Search**            | Citation-grounded `search_knowledge` for runbooks/SOPs |
| 💾 **Cosmos DB**                  | Incident, report, session, and audit storage |
| 📊 **Log Analytics**              | Container logs and monitoring |
| 🔐 **Key Vault**                  | Stores Cosmos, Search, and ACS secrets |
| 📞 **Azure Communication Services** | Optional voice/phone channel support |

> ℹ️ **Lab note:** The real All Clear `azure.yaml` deploys both `backend` and `frontend` services to Azure Container Apps using local Docker builds and direct registry pushes. `infra/main.bicep` names the backend Container App `${prefix}-backend` and frontend `${prefix}-frontend`, where `prefix` is derived from the `resourcePrefix` and deployment token.

---

## 📝 Step-by-Step Instructions

### 🔹 Event path: verify the shared backend (required, 5 minutes)

The facilitator supplies `SHARED_BACKEND_URL`. This is the achievable happy
path for the timed workshop; it avoids making every participant wait for
OpenAI, Search, Cosmos, Container Apps, and local Docker provisioning.

```bash
export BACKEND_URL="$SHARED_BACKEND_URL"
curl --fail --max-time 10 "$BACKEND_URL/api/health"
curl --fail --max-time 10 "$BACKEND_URL/api/openapi.json" >/dev/null
```

If either check fails, report it to the facilitator and use the pre-created
gateway or another shared backend. Do not begin an individual `azd up` attempt
during the timed APIM stage.

### 🔹 Eval-CI exercise: prove the quality gate (10 minutes, no Azure)

The backend workflow runs the existing mock-mode classification verifier on
every push, pull request, and manual dispatch. This is the credential-free
deployment gate: it proves the evaluator is live before anyone spends time on
Azure provisioning.

Run the same check locally from `backend/`:

```bash
python scripts/check_eval.py --min-accuracy 0.90
```

✅ **Checkpoint:** the command reports `PASS` at or above 0.90 (the current
fixture is expected to score 60/60). In GitHub Actions, the
**Run classification eval checkpoint** step must be green in
`.github/workflows/allclear-backend-ci.yml`.

### 🔹 Step 1: Prepare local Docker builds

The workshop deployment lane **requires a working local Docker daemon**. The repo's `azure.yaml` sets `remoteBuild: false` for both services, so `azd up` builds images locally and pushes them directly to Azure Container Registry. The supplied Codespace/devcontainer includes Docker; local users must install and start Docker Desktop or an equivalent daemon.

This avoids ACR Tasks queues, which can leave a fresh registry waiting for a remote build agent without useful progress. Use Step 2 for a local application sanity check before deployment.

#### 1a: 🔍 Check Docker Installation

```bash
# ✅ Verify Docker is installed and running
docker --version
docker info

# ✅ Verify Docker Compose is available
docker compose version
```

If Docker is not installed, see [Docker Desktop installation guide](https://docs.docker.com/desktop/).

#### 1b: 📄 Review the Dockerfile

Your backend Dockerfile should look similar to:

```dockerfile
# 🐳 Backend Dockerfile
FROM python:3.12-slim

WORKDIR /app

# 📦 Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 📋 Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 💻 Copy application code
COPY . .

# 🔒 Create non-root user for security
RUN useradd --create-home --shell /bin/bash appuser
USER appuser

EXPOSE 8000

# 💚 Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Key elements:

- 🏗️ **Multi-stage builds** for smaller images (if needed)
- 🔒 **Non-root user** for security
- 💚 **Health check** for container orchestration
- 📦 **Proper caching** of dependencies

**Task:** Review your docker-compose.yml and ensure all services are defined correctly. 📝

### 🔹 Step 2: Test Locally with Docker Compose (Optional)

Build and run your containers locally as an optional application sanity check. Docker itself is required for `azd up`.

#### 2a: 🔨 Build the Containers

```bash
# 🔨 Build all services
docker compose build

# 🔨 Or build a specific service
docker compose build backend
```

#### 2b: 🚀 Start the Services

```bash
# 🚀 Start all services in detached mode
docker compose up -d

# 📋 Watch the logs
docker compose logs -f
```

#### 2c: ✅ Verify Services are Running

```bash
# 📊 Check container status
docker compose ps

# Expected output:
# NAME                    STATUS              PORTS
# allclear-backend-1      Up (healthy)        0.0.0.0:8000->8000/tcp
# allclear-frontend-1     Up                  0.0.0.0:3000->80/tcp
```

#### 2d: 🧪 Test the Health Endpoint

```bash
# 💚 Test backend health
curl http://localhost:8000/api/health
```

#### 2e: 🌐 Test the Application

Open your browser and navigate to:

- 🎨 Frontend: http://localhost:3000
- 📚 Backend API docs: http://localhost:8000/docs

### 🔹 Step 3: Install and Configure azd

#### 3a: 📦 Install Azure Developer CLI

```bash
# 🪟 Windows (PowerShell)
winget install microsoft.azd

# 🍎 macOS
brew tap azure/azd && brew install azd

# 🐧 Linux
curl -fsSL https://aka.ms/install-azd.sh | bash
```

Verify installation:

```bash
azd version
# Expected: azd version 1.20+ (or later)
```

#### 3b: 🔐 Authenticate with Azure

```bash
# 🔐 Login to Azure (interactive)
azd auth login

# 🌐 This will open a browser for authentication
# ✅ After login, you'll see: Logged in to Azure.
```

If interactive login is blocked by Conditional Access (`AADSTS53003`), use service principal auth:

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

### 🔹 Step 4: Initialize azd Environment

```bash
# 🏗️ Initialize azd in your project
azd init

# 🌍 Create a new environment (e.g., dev, staging, prod)
azd env new dev

# ⚙️ Set environment-specific values
azd env set AZURE_LOCATION southcentralus
azd env set AZURE_SUBSCRIPTION_ID <your-subscription-id>
azd env set AZURE_RESOURCE_GROUP <your-resource-group>
```

### 🔹 Step 5: Deploy with azd up

#### 5a: 🚀 Run azd up

The magic command that provisions AND deploys:

```bash
# 🚀 Provision infrastructure and deploy application
azd up
```

For scripted/CI runs, use:

```bash
azd up --no-prompt
```

This single command:

1. ☁️ Creates all Azure resources defined in your Bicep templates
2. 🏭 Builds your Docker containers locally and pushes them to Azure Container Registry
3. ⬆️ Pushes images to Azure Container Registry
4. 🚀 Deploys containers to Azure Container Apps
5. ⚙️ Configures networking and environment variables

#### 5b: 📊 Monitor the Deployment

```
Provisioning Azure resources (azd provision)
  (✓) Done: Resource group: rg-<azd-env>
  (✓) Done: Azure OpenAI: <prefix>-openai
  (✓) Done: Container Apps Environment: <prefix>-env
  (✓) Done: Container Registry: <prefix-without-dashes>acr
  ...

Deploying services (azd deploy)
  (✓) Done: Building container image
  (✓) Done: Pushing to registry
  (✓) Done: Deploying backend
  (✓) Done: Deploying frontend

SUCCESS: All Clear was provisioned and deployed to Azure. 🎉
```

#### 5c: 🔗 Get Deployment URLs

```bash
# 📋 Show deployed service endpoints
azd show

# Output:
# Service           Endpoint
# backend           https://<prefix>-backend.<region>.azurecontainerapps.io
# frontend          https://<prefix>-frontend.<region>.azurecontainerapps.io
```

### 🔹 Step 6: Seed the knowledge base

After `azd up` succeeds, seed Azure AI Search. The app expects the index name `knowledge-base`.

**PowerShell (Windows or Codespaces PowerShell):**

```powershell
python backend\scripts\seed_knowledge_base.py
```

**Bash (Codespaces/Linux/macOS):**

```bash
python backend/scripts/seed_knowledge_base.py
```

✅ **Checkpoint:** the script completes and reports documents loaded into the `knowledge-base` index.

### 🔹 Step 7: Verify Deployment and Cosmos persistence

#### 7a: 💚 Test the Health Endpoint

`/api/health` proves the container is running, but it does **not** prove Cosmos DB writes are working.

**PowerShell:**

```powershell
$BACKEND_URL = azd env get-value AZURE_CONTAINERAPP_URL

# 💚 Test health endpoint
curl.exe "$BACKEND_URL/api/health"
```

**Bash:**

```bash
BACKEND_URL=$(azd env get-value AZURE_CONTAINERAPP_URL)
curl -s "$BACKEND_URL/api/health"
```

#### 7b: 🛰️ Submit an Incident Signal and confirm persistence

Submit one signal through the same chat endpoint the frontend uses and confirm an incident is returned and persisted in Cosmos DB.

**PowerShell:**

```powershell
$body = '{"message":"Water main break flooding Frederick Road"}'
curl.exe -X POST "$BACKEND_URL/api/chat" `
  -H "Content-Type: application/json" `
  -d $body
```

**Bash:**

```bash
curl -s -X POST "$BACKEND_URL/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message":"Water main break flooding Frederick Road"}'
```

✅ **Checkpoint:** the response includes an All Clear incident (for example an `AC-####` id), severity/SLA routing, and queue assignment. In live mode this verifies Cosmos writes; the health endpoint alone does not.

### 🔹 Step 8: View Logs and Monitoring

#### 8a: 📋 View Container Logs

```bash
# 📋 Stream logs from the backend Container App created by azd
RG=$(azd env get-value AZURE_RESOURCE_GROUP)
BACKEND_APP=$(az containerapp list --resource-group "$RG" --query '[?tags."azd-service-name"==`backend`].name | [0]' -o tsv)
az containerapp logs show \
  --name "$BACKEND_APP" \
  --resource-group "$RG" \
  --follow
```

#### 8b: 📊 Access Log Analytics

1. 🌐 Navigate to Azure Portal
2. 🔍 Find your Log Analytics workspace
3. 📝 Run queries to analyze All Clear

### 🔹 Step 9: Keep Your Assigned Resource Group

Your numbered resource group, such as `rg-allclear-p07`, is pre-created and reused
across labs. Do not delete it or its shared resources. The root, starter and
solution `azure.yaml` files include a required `predown` hook that blocks
`azd down` with an error before teardown. Preserve this hook when editing or
copying the configuration.

```bash
# Update application code in the already-configured environment without teardown.
azd deploy
```

For a data or infrastructure reset, stop and ask your instructor. Do not remove
the hook, use `az group delete`, or try to recreate your assigned group.
Redeployment does not clear incident/report history.

The hook prevents accidental project teardown; it is not an Azure authorization
boundary. Administrators must ensure participant access does not grant resource
group deletion, including through inherited roles. This lab change does not
modify Azure permissions or stop ongoing charges; final cleanup is staff-owned.

---

## ✅ Deliverables

By the end of this lab, you should have:

| 📋 Deliverable       | ✅ Success Criteria                                    |
| -------------------- | ------------------------------------------------------ |
| 🐳 Local Docker Test | Optional: All Clear runs successfully with `docker compose up` |
| 📄 azd Configuration | `azure.yaml` properly configured for your services     |
| ☁️ Azure Deployment  | Application deployed with `azd up`                     |
| 📚 Knowledge Seed    | `knowledge-base` index seeded with `python backend/scripts/seed_knowledge_base.py` |
| 💾 Cosmos Check      | `POST /api/chat` returns and persists an incident      |
| 📊 Monitoring Access | Able to view container logs in Azure                   |

---

## 🔧 Troubleshooting Tips

### ⚡ Quick Fixes (Under 2 Minutes)

| ❌ Error                    | ✅ Quick Fix                                 |
| --------------------------- | -------------------------------------------- |
| `docker: command not found` | Install/start Docker Desktop locally, or use the supplied Codespace/devcontainer |
| `azd: command not found`    | Restart terminal after installation          |
| `UNAUTHORIZED` during push  | Run `azd auth login` again                   |
| Container exits immediately | Check logs: `docker compose logs backend`    |
| Port already in use         | Stop other containers: `docker compose down` |

### ⚠️ Common Issues

**Issue:** Docker build fails with "no such file or directory"

- ✅ **Solution:** Ensure you're running commands from the project root
- ✅ **Solution:** Verify all file paths in Dockerfile are correct
- ✅ **Solution:** Check that requirements.txt exists in the backend directory

**Issue:** `azd up` fails with authentication error

- ✅ **Solution:** Run `azd auth login` again
- ✅ **Solution:** Verify your Azure subscription is active
- ✅ **Solution:** Check that you have Contributor access to the subscription

**Issue:** `azd up` fails with `MissingSubscriptionRegistration`

- ✅ **Solution:** Ask a subscription admin to register required providers:
  ```bash
  az provider register -n Microsoft.App --subscription <sub-id> --wait
  az provider register -n Microsoft.Web --subscription <sub-id> --wait
  ```

**Issue:** Cosmos DB creation fails due regional capacity

- ✅ **Solution:** Use a dedicated Cosmos region parameter (for example `canadacentral`)
- ✅ **Solution:** Keep app hosting in your primary region and Cosmos in an allowed region
- ✅ **Solution:** For lab continuity, temporarily deploy mock mode then re-enable Cosmos

**Issue:** Container fails to start in Azure

- ✅ **Solution:** Check container logs: `az containerapp logs show`
- ✅ **Solution:** Verify environment variables are set correctly
- ✅ **Solution:** Ensure the health check endpoint returns 200

### 📋 Debugging Checklist

1. [ ] 🏭 Docker is running and `azure.yaml` uses `remoteBuild: false`
2. [ ] 🔨 `docker compose build` completes without errors
3. [ ] 🚀 Optional: `docker compose up` shows healthy containers
4. [ ] 💚 Health endpoint returns 200 locally if you ran the optional local lane
5. [ ] 🔐 `azd auth login` successful
6. [ ] ☁️ `azd up` completes without errors
7. [ ] 📚 `knowledge-base` seed script completes
8. [ ] 💾 `POST /api/chat` returns and persists an incident
9. [ ] 📋 Container logs show no errors

---

## 📚 Additional Resources

- 📖 [Azure Developer CLI Overview](https://learn.microsoft.com/azure/developer/azure-developer-cli/overview)
- 📦 [Azure Container Apps Documentation](https://learn.microsoft.com/azure/container-apps/)
- 🐳 [Docker Best Practices](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- 🏗️ [Bicep Documentation](https://learn.microsoft.com/azure/azure-resource-manager/bicep/)
- 📊 [Azure Monitor Container Insights](https://learn.microsoft.com/azure/azure-monitor/containers/container-insights-overview)

---

## 🎉 Summary

In this lab, you learned how to:

1. 🏭 **Build and push locally** - Deploy without depending on ACR Tasks queues
2. 📄 **Configure azure.yaml** - Define All Clear service structure for azd
3. 🚀 **Deploy with azd up** - Provision infrastructure and deploy in one command
4. ✅ **Verify deployment** - Seed `knowledge-base`, then test `/api/chat` incident persistence in Azure
5. 📊 **Monitor All Clear** - View logs and set up alerts

Your All Clear incident-triage system is now running in production on Azure Container Apps, ready to handle incident signals at surge scale. 🎉

---

## 🏆 Congratulations!

You have successfully deployed your All Clear incident-triage pipeline to Azure. The All Clear pipeline from Labs 04 and 05 is now:

- 🐳 Containerized and portable
- ☁️ Running in Azure Container Apps
- 💚 Monitored with health checks
- 🌐 Accessible via public endpoints

This completes the deployment phase of the builder lab. You now have a fully functional All Clear incident-triage system running in the cloud.

---

## 📊 Version Matrix

| Component         | Required Version | Tested Version |
| ----------------- | ---------------- | -------------- |
| 🐳 Docker         | 20.10+           | 27.x         |
| 📦 Docker Compose | 2.0+             | 2.32+         |
| ☁️ azd            | 1.10+             | 1.20.3          |
| 🔧 Azure CLI      | 2.60+            | 2.77.0         |
| 🏗️ Bicep          | 0.28+            | 0.32+        |

---

<div align="center">

[← Lab 05](../05-agent-orchestration/README.md) | **Lab 06** | [Lab 07 →](../07-mcp-server/README.md)

📅 Last Updated: 2026-02-26 | 📝 Version: 1.1.0

</div>
