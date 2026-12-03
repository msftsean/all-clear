# Feature Specification: All Clear Consolidation

**Feature Branch**: `main`
**Created**: 2026-09-20
**Status**: Complete
**Input**: Consolidate the repository on the All Clear incident-triage product and
remove retired support-domain behavior and materials.

## User Scenarios & Testing

### User Story 1 - Operate one incident-triage product (Priority: P1)

A responder submits a signal through text, voice, or phone and receives the same
All Clear incident-triage behavior regardless of channel.

**Why this priority**: The bounded incident pipeline is the product; legacy
support-domain behavior cannot coexist with it.

**Independent Test**: Run the mock pipeline with a field hazard and verify it opens
an `AC-####` incident with an All Clear queue and severity.

**Acceptance Scenarios**:

1. **Given** a field-hazard signal, **When** it reaches the pipeline, **Then** the
   system classifies, routes, and opens or attaches an incident without a
   retired support-domain API.
2. **Given** a crisis signal through text or voice, **When** it is processed,
   **Then** the system returns the deterministic safety escalation without
   self-service knowledge content.

### User Story 2 - Learn and demonstrate All Clear consistently (Priority: P2)

A participant, coach, or stakeholder uses any companion site and receives the
same All Clear explanation of signals, incidents, surge deduplication, severity,
SLA, safety, voice/phone intake, and ClearBoard.

**Why this priority**: The public educational surfaces must not teach a retired
product model.

**Independent Test**: Build each companion site and scan tracked content for retired
branding and support-domain terminology.

**Acceptance Scenarios**:

1. **Given** a visitor opens the workshop, coach, hackathon, or operations site,
   **When** they follow its main flow, **Then** it presents only All Clear
   incident-triage concepts and does not expose retired-domain language.
2. **Given** a contributor searches tracked content, **When** they scan for
   retired product identifiers, **Then** no active reference remains.

### User Story 3 - Plan future work against current governance (Priority: P3)

A contributor starts a new feature with Spec Kit and receives templates and
governance that reflect the current system instead of deleted workflows.

**Why this priority**: Stale planning artifacts create future regressions.

**Independent Test**: Review the Constitution and templates for current domain
language, required safety gates, and active verification expectations.

**Acceptance Scenarios**:

1. **Given** a new feature plan, **When** its Constitution Check is completed,
   **Then** it covers bounded authority, escalation, PII, mock mode, and verifiers.
2. **Given** a generated task list, **When** behavior changes, **Then** it includes
   focused validation and direct documentation updates.

## Requirements

### Functional Requirements

- **FR-001**: The runtime MUST use the signal-to-incident pipeline and MUST NOT expose
  retired support-domain or mutable-branding APIs.
- **FR-002**: Voice and phone tool definitions MUST use incident terminology and the
  same safety override as text intake.
- **FR-003**: Companion sites and seed knowledge MUST use All Clear domain language.
- **FR-004**: Retired support-domain classifiers, data, scenarios, assets,
  runbooks, and planning records MUST be removed.
- **FR-005**: The Spec Kit Constitution, active spec, plan, tasks, and templates MUST
  define the current All Clear architecture and validation gates.
- **FR-006**: Conversation history MUST fail closed until the backend can bind
  records to a verified server-side owner; caller-supplied session IDs and hashes
  MUST NOT authorize retrieval.
- **FR-007**: Phone transcript delivery MUST be call-scoped and PII-redacted before
  publication or logging, and MUST fail closed until call ownership and ACS ingress
  are verifiable.
- **FR-008**: Realtime sessions MUST use server-generated session IDs and the
  server-owned safety prompt; the Lab 07 offline verifier MUST fail on tool errors.
- **FR-009**: Both Lab 07 MCP variants MUST detect PII from original input at
  the boundary, send only redacted text to models, logs, and storage, and pass the
  trusted PII flag separately into Lab 05 deterministic routing. QueryAgent
  output MUST NOT clear that flag; PII alone MUST trigger escalation for otherwise
  benign requests without changing severity/SLA.

### Preserve pre-created participant resource groups (2026-12-03)

- The root project and both standalone Lab 06 `azure.yaml` configurations MUST
  reject `azd down` through a required project-level `predown` hook that exits
  nonzero and does not continue on error.
- The guard MUST block teardown regardless of whether `AZURE_RESOURCE_GROUP` is
  set. It MUST NOT offer a force, purge or environment-variable override.
- Participant instructions MUST preserve numbered pre-created resource groups,
  remove group-deletion cleanup commands, and direct application updates to
  `azd deploy` in the existing environment. Data/infrastructure reset and final
  cost cleanup MUST be instructor-owned; redeploy MUST NOT be called a data reset.
- Verification MUST run the hook in isolation and through `azd hooks run predown`,
  never `azd down` or any live Azure delete operation.
- Local hooks MUST NOT be claimed as an Azure authorization boundary or a global
  CLI change. Administrators MUST separately ensure effective participant roles
  do not grant resource-group deletion. No live RBAC or resource change is
  authorized by this repository correction.
- Runtime safety controls, incident/report history, mock mode, deployment hooks
  and existing service/infrastructure configuration MUST remain unchanged.

### Key Entities

- **Signal**: An attributable inbound report received from any supported channel.
- **Incident**: The operational event represented by one or more signals.
- **Report**: The association created when a signal attaches to an incident.
- **Queue**: An All Clear destination work stream.
- **Sitrep**: A citation-grounded operational summary.

## Success Criteria

- **SC-001**: The mock pipeline opens an `AC-####` incident for a representative
  field-hazard signal.
- **SC-002**: Focused schema, safety, and voice endpoint tests pass.
- **SC-003**: The primary frontend and all companion sites typecheck and build.
- **SC-004**: A tracked-content scan returns zero retired-brand matches.
- **SC-005**: Focused privacy/realtime tests and both offline Lab 07 MCP probe
  variants pass; unauthenticated history, transcript, and ACS-ingress access is
  rejected without contacting live services.
- **SC-006**: Offline Lab 07 regression tests prove PII-triggered escalation
  despite model `pii_detected=false`, redaction across model/log/storage/output
  surfaces, and no PII false-positive from a literal redaction marker.

## Verification Record (Nov 17, 2026)

**Specification Status**: Complete and aligned with active code.

| Criterion | Evidence | Status |
|-----------|----------|--------|
| Mock pipeline operates offline | `MOCK_MODE=true`, UI shows `MODEL: MOCK-CLASSIFIER` | ✅ Pass |
| Backend test count | 347 tests verified (pytest: `test_schemas.py`, `test_voice/test_safety_net.py`, `test_voice/test_endpoints.py`) | ✅ Pass (Nov 17) |
| Frontend test count | 4 tests verified (vitest) | ✅ Pass (Nov 17) |
| RouterExecutor: zero LLM calls | Code inspection: `app/agents/router_agent.py` is deterministic, rule-based | ✅ Pass |
| 96% score definition | Surge-resilience metric (dedup/routing crash-free), not accuracy | ✅ Clarified |
| Quickstart accuracy | Mock-mode startup, Copilot CLI binary at `~/.local/bin/copilot`, GHE.com sign-in | ✅ Verified |
| Participant doc links | All canonical paths verified; no coach-only content exposed | ✅ Pass |
