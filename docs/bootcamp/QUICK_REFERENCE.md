# All Clear Boot Camp - Quick Reference

A cheat sheet of commonly used commands, file locations, and reference tables.

**Revision:** 2 | **Resource safety:** 🛡️ Preserve assigned groups | **Reset:** Redeploy or instructor assistance

---

## Key Commands

### Backend (Mock Mode)

```bash
# Start backend with mock services (no Azure credentials needed)
cd backend
ENVIRONMENT=test MOCK_MODE=true python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Check mock mode is active
curl http://127.0.0.1:8000/api/health
# Response must include: "mock_mode": true

# Run tests in mock mode (347 backend tests verified Nov 17)
PYTHONPATH=. python -m pytest tests/test_schemas.py tests/test_voice/test_safety_net.py tests/test_voice/test_endpoints.py -q
```

### Frontend (No Azure)

```bash
cd frontend

# Install dependencies (Node 18)
npm install

# Start dev server
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort

# Open in browser
# http://127.0.0.1:5173
# UI should show MODEL: MOCK-CLASSIFIER in top-right

# Build for production
npm run build

# Run frontend tests (4 tests verified Nov 17)
npm test
```

### Copilot CLI Setup (GitHub Enterprise)

```bash
# Install Copilot CLI binary (npm requires Node 22+, so we use binary)
curl -fsSL https://gh.io/copilot-install | bash

# Binary location
~/.local/bin/copilot --version

# Sign in with GitHub Enterprise (never default GitHub or PAT)
copilot login --host established-corp-emu-enterprise.ghe.com
# Choose: "Open in VS Code Desktop" if browser auth appears
# Never paste a personal access token

# Verify login
copilot chat "explain my project"
```

### VS Code Copilot Settings

Ensure `.vscode/settings.json` has:

```json
{
  "github-enterprise.uri": "established-corp-emu-enterprise.ghe.com",
  "github.copilot.advanced.authProvider": "github-enterprise"
}
```

### Git

```bash
# Clone the repository
git clone https://github.com/Public-sector-hacks-Org/all-clear.git

# Check status
git status

# Stage and commit
git add <file>
git commit -m "Your message"

# Push changes
git push origin main

# Pull latest changes
git pull origin main

# Create a feature branch
git checkout -b feature/my-feature
```

### Docker (Optional for local compose exercises)

```bash
# Build and start services (optional; devcontainer has backend/frontend)
docker compose up --build

# View running containers
docker ps

# Stop all services
docker compose down
```

### Python / pip

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Activate virtual environment (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest

# Run tests with coverage
pytest --cov=app --cov-report=html

# Start FastAPI server
uvicorn app.main:app --reload --port 8000

# Check code style
ruff check .
```

### Node.js / npm

```bash
# Install dependencies (Node 18 in devcontainer)
npm install

# Start development server
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort

# Run tests (4 frontend tests verified Nov 17)
npm test

# Build for production
npm run build

# Lint code
npm run lint
```

---

## Mock Mode Reference

**Mock mode** runs the entire pipeline offline without Azure credentials.

### Environment Variables

```bash
# Activate mock mode (whole lab offline)
export ENVIRONMENT=test
export MOCK_MODE=true

# Start backend
cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Start frontend
cd frontend && npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

### Health Endpoints

```bash
# Backend mock health check
curl http://127.0.0.1:8000/api/health
# Response: {"status": "ok", "mock_mode": true, ...}

# Frontend
# http://127.0.0.1:5173
# ClearBoard should display: MODEL: MOCK-CLASSIFIER
```

### Test Coverage

| Coverage | Count | Verified |
|----------|-------|----------|
| Backend tests (pytest) | 347 | Nov 17 |
| Frontend tests (vitest) | 4 | Nov 17 |
| **96% score** | Surge resilience (dedup/routing without crashes) | Not accuracy |

**Routing Decision**: Zero LLM calls by design. RouterExecutor is deterministic and rule-based.

---

## Azure (Optional Stretch Goal)

The lab runs fully in mock mode. Azure deployment is optional and uses resource group naming convention `rg-allclear-pNN` in East US 2 (max 6 participant deployments + 1 demo). Embeddings: Standard tier.

### Azure CLI (Optional)

```bash
# Login to Azure
az login

# Use the existing group assigned to your roster number; do not create a group.

# View resource group
az group show --name rg-allclear-pNN --output table

# List subscriptions
az account list --output table

# Set subscription
az account set --subscription "<subscription-id>"

# Search for available Azure OpenAI deployments
az cognitiveservices account list --query "[].{name:name, endpoint:properties.endpoint}" --output table
```

### Azure Developer CLI (Optional)

```bash
# Login
azd auth login

# Initialize project
azd init

# Deploy to Azure (infrastructure + application)
azd up

# Deploy only infrastructure (Bicep)
azd provision

# Redeploy application code without deleting the resource group
azd deploy

# View environment variables
azd env get-values

```

**Do not run `azd down` or `az group delete`.** Assigned resource groups are
pre-created and reused across labs. The project and Lab 06 configurations block
teardown through a required `predown` hook; do not remove or bypass it. Ask your
instructor for an approved reset. Local hooks do not replace Azure permission
restrictions, and redeploying does not clear incident/report history.

### Voice Health Check
```bash
curl http://localhost:8000/api/realtime/health
```

### Phone Health Check
```bash
curl http://localhost:8000/api/phone/health
```

**Phone demos:** optional stretch goal only. Use an ACS number purchased for your
own deployment; never reuse another team's or instructor's number.

### Voice Environment Variables
| Variable | Description | Default |
|----------|-------------|---------|
| `VOICE_ENABLED` | Enable browser voice | `true` |
| `AZURE_OPENAI_REALTIME_DEPLOYMENT` | Realtime API deployment name | `gpt-realtime` |
| `REALTIME_VOICE` | Voice model (marin, cedar, alloy, shimmer, echo) | `marin` |
| `MAX_VOICE_SESSION_DURATION` | Max session in seconds | `600` |

### Phone Environment Variables
| Variable | Description | Required |
|----------|-------------|----------|
| `PHONE_ENABLED` | Enable phone integration | `true` |
| `AZURE_ACS_ENDPOINT` | ACS resource endpoint | Yes (production) |
| `ACS_PHONE_NUMBER` | E.164 phone number purchased for this deployment | Yes (phone stretch goal only) |
| `PHONE_CALLBACK_BASE_URL` | Public HTTPS callback URL | Yes (production) |

### Key Voice/Phone URLs
| URL | Purpose |
|-----|---------|
| `/api/realtime/health` | Voice availability check |
| `/api/realtime/session` | Create ephemeral voice token |
| `/api/phone/health` | Phone availability check |
| `/api/phone/incoming` | Event Grid webhook (ACS) |
| `/api/phone/transcripts/stream` | SSE live transcript stream |
| `/ws/acs-media` | ACS media WebSocket bridge |
| `/live` | Audience-facing call transcript view |
| `/runbook` | Presenter's demo script (private) |

### Architecture Flows

**Voice:**
```
Browser mic → WebRTC → Azure OpenAI Realtime → Tool calls → 3-agent pipeline → Spoken + text response
```

**Phone:**
```
Caller → PSTN → ACS → Event Grid → Backend → WS bridge → Azure OpenAI Realtime → 3-agent pipeline → Audio → Caller
```

---

## File Locations by Lab

| Lab | Key Files |
|-----|-----------|
| **00-setup** | `labs/00-setup/verify_environment.py`, `labs/00-setup/.env.template` |
| **01-understanding-agents** | `labs/01-understanding-agents/exercises/01a-intent-classification.md`, `labs/01-understanding-agents/exercises/01b-prompt-engineering.md` |
| **02-azure-mcp-setup** | `labs/02-azure-mcp-setup/start/mcp-config.json.template`, `labs/02-azure-mcp-setup/solution/mcp-config.json` |
| **03-spec-driven-development** | `labs/03-spec-driven-development/templates/spec-template.md`, `labs/03-spec-driven-development/templates/constitution-template.md` |
| **04-build-rag-pipeline** | `labs/04-build-rag-pipeline/start/search_tool.py`, `labs/04-build-rag-pipeline/start/retrieve_agent.py` |
| **05-agent-orchestration** | `labs/05-agent-orchestration/start/query_agent.py`, `labs/05-agent-orchestration/start/router_agent.py`, `labs/05-agent-orchestration/start/action_agent.py` |
| **06-deploy-with-azd** | `labs/06-deploy-with-azd/infra/main.bicep`, `labs/06-deploy-with-azd/exercises/06a-local-docker.md` |

### Project Structure

```
all-clear/
├── backend/                 # FastAPI Python backend
│   ├── app/
│   │   ├── agents/         # QueryAgent, RouterExecutor, ActionAgent
│   │   ├── api/            # REST endpoints
│   │   ├── models/         # Pydantic schemas
│   │   └── services/       # Azure integrations
│   └── tests/
├── frontend/                # React TypeScript frontend
│   └── src/
│       ├── components/
│       └── services/
├── labs/                    # Boot Camp lab exercises
├── infra/                   # Azure Bicep templates
├── docs/                    # Documentation
└── docker-compose.yml
```

---

## Common Azure CLI Commands

```bash
# Search Service
az search service create --name <name> --resource-group <rg> --sku basic
az search admin-key show --service-name <name> --resource-group <rg>

# Cosmos DB
az cosmosdb create --name <name> --resource-group <rg>
az cosmosdb keys list --name <name> --resource-group <rg>

# Container Apps
az containerapp create --name <name> --resource-group <rg> \
  --environment <env-name> --image <image>
az containerapp logs show --name <name> --resource-group <rg>

# Key Vault
az keyvault create --name <name> --resource-group <rg>
az keyvault secret set --vault-name <name> --name <secret-name> --value <value>
az keyvault secret show --vault-name <name> --name <secret-name>
```

---

## GitHub Copilot Shortcuts

| Action | Windows/Linux | macOS |
|--------|---------------|-------|
| Accept suggestion | `Tab` | `Tab` |
| Dismiss suggestion | `Esc` | `Esc` |
| Next suggestion | `Alt + ]` | `Option + ]` |
| Previous suggestion | `Alt + [` | `Option + [` |
| Open Copilot Chat | `Ctrl + Shift + I` | `Cmd + Shift + I` |
| Inline Chat | `Ctrl + I` | `Cmd + I` |

### Copilot Chat Commands

```
@workspace   - Ask about your entire codebase
@terminal    - Ask about terminal commands
@azure       - Query Azure resources (with MCP)
/explain     - Explain selected code
/fix         - Fix issues in selected code
/tests       - Generate tests for selected code
/doc         - Generate documentation
```

---

## Incident Intent Categories

These are representative incident-triage categories used in All Clear signals:

| Intent | Description | Example Triggers |
|--------|-------------|------------------|
| `life_safety` | Immediate risk to people | "downed power line", "sparking", "injury", "fire" |
| `utility_outage` | Water, power, or service interruption | "water main break", "power outage", "flooding" |
| `infrastructure_damage` | Roads, buildings, or field assets impaired | "blocked road", "sinkhole", "tree on line" |
| `compliance` | Statutory or regulated reporting clock | "breach notification", "recall", "NFIRS", "NIBRS" |
| `customer_comms` | Public updates and status questions | "when restored", "what should residents do" |
| `general` | Ambiguous signal requiring triage | Mixed, incomplete, or unclear reports |

---

## Queue Routing Table

| Intent | Primary Queue | Fallback | Incident ID |
|--------|-------------------|----------|---------------|
| `life_safety` | `field-operations` | `escalations` | `AC-####` |
| `utility_outage` | `field-operations` | `customer-comms` | `AC-####` |
| `infrastructure_damage` | `field-operations` | `engineering` | `AC-####` |
| `compliance` | `compliance-desk` | `escalations` | `AC-####` |
| `customer_comms` | `customer-comms` | `escalations` | `AC-####` |
| `general` | `escalations` | `customer-comms` | `AC-####` |

---

## Agent Pipeline Flow

```
Signal --> QueryAgent --> RouterExecutor --> ActionAgent --> Response/Sitrep
   |                            |
   +-------- preserved as report/dedup evidence ----------------+
```

| Agent | Input | Output | Responsibility |
|-------|-------|--------|----------------|
| **QueryAgent** | Raw signal text | `SignalClassification` | Classify only; no routing or record writes |
| **RouterExecutor** | Classification + open incidents | `RoutingDecision` | Deterministic zero-LLM dedup, severity/SLA, escalation |
| **ActionAgent** | Routing decision | Incident, knowledge answer, or sitrep | Act only through approved tools |

---

## Environment Variables Reference

```bash
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_API_KEY=your-search-api-key
AZURE_SEARCH_INDEX_NAME=knowledge-base

# Cosmos DB (optional)
COSMOS_ENDPOINT=https://your-cosmos.documents.azure.com:443/
COSMOS_KEY=your-cosmos-key
COSMOS_DATABASE=allclear

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
```

---

## Useful URLs (Local Development)

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Documentation (Swagger) | http://localhost:8000/docs |
| API Documentation (ReDoc) | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/api/health |
| LivePage (phone demo audience view) | http://localhost:5173/live |
| RunbookPage (presenter demo script) | http://localhost:5173/runbook |

---

## Troubleshooting Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| Port 8000 in use | `netstat -ano \| findstr :8000` then `taskkill /PID <pid> /F` |
| Python not found | Ensure `.venv` is activated |
| npm install fails | Delete `node_modules/` and `package-lock.json`, retry |
| Azure CLI not authenticated | Run `az login` |
| Docker not starting | Ensure Docker Desktop is running |
| Copilot not suggesting | Check Copilot icon in VS Code status bar |
