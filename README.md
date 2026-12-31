# Company OS

**One agent runtime. Eight personalities. Skills discovered progressively. A company operating loop.**

This reference implementation simulates a one-person AI automation agency whose internal staff are configurable agent personalities. The same Python `Agent` class handles strategy, research, marketing, sales, operations, customer success, finance and analytics. It starts the day, delegates work, discovers skills, executes allowed adapters, proposes external actions for review, closes the day and feeds observations into tomorrow's plan.

The default demo runs locally with Python 3.11+ and uses only the standard library. All customers, business metrics and financial records are fictional. No posts, messages, payments, deployments or other external actions occur, even if you approve a simulated proposal.

## Quick start

From this repository's root:

```bash
python -m company_os run --date 2027-01-01 --days 2
python -m company_os status --date 2027-01-01
python -m company_os trace --date 2027-01-01
python -m company_os artifacts --date 2027-01-01
python -m company_os approve 2027-01-01:campaign:publish_campaign
python -m company_os reject 2027-01-01:pipeline:contact_leads
python -m unittest discover -s tests -v
```

The `approve` command changes only a local simulation record. View live approval state with `status` after deciding. The day-end digest is an immutable snapshot made before later human review. Set `--db /path/to/company.sqlite` before the command to use a different database. Keep a separate database for different scenarios.

## Architecture

```mermaid
flowchart TD
    F[Founder / mission / constraints] --> CEO[CEO personality]
    CEO --> Q[Persistent task DAG / scheduler]
    Q --> A[Shared Agent.run]
    P[Personality config: role, name, values, scopes] --> A
    Q --> A
    A --> D[1. Discover skill metadata]
    D --> B[Planner: offline or LLM]
    B --> L[2. Activate chosen SKILL.md]
    L --> R[3. Load selected reference on demand]
    L --> T[Allowlisted adapter]
    R --> T
    T --> S[(SQLite artifacts and audit trace)]
    T --> G[Approval and budget gate]
    G --> O[Operator decision]
    O --> X[Simulated execution only]
    S --> H[Analytics and executive digest]
    H --> Q
```

### Eight personalities; one code path

| Persona | Purpose | Example loaded skills |
|---|---|---|
| CEO | Operating priorities and daily close | operating-plan, executive-reporting |
| Research | Evidence and opportunities | market-research |
| Marketing | Content and distribution | content-strategy, distribution-proposal |
| Sales | Qualify prospects and draft outreach | lead-qualification, outreach-proposal |
| Operations | Delivery and quality gates | delivery-planning |
| Customer success | Ticket triage | support-triage |
| Finance | Cash and spending limits | financial-control |
| Analytics | Conversion and learning | performance-analysis, learning-feedback |

Personalities are declarative entries in `config/company.json`. Change their name, voice, scope and task goals without subclassing or copying agent code.

### Progressive skill discovery

The runtime does not put entire skill files in every model context.

1. Read `skills/index.json`, a compact manifest of names, descriptions, capabilities, scope, prerequisites, risk and adapter.
2. Filter by the role's allowed scopes, remaining task capabilities and satisfied prerequisites. Give the planner only the eligible summaries and relevant artifacts.
3. Activate just the chosen `SKILL.md`. A skill with an explicitly needed document can load it separately, such as the content skill's brand reference.
4. Invoke the trusted adapter, record an artifact and rediscover eligible skills. This unlocks prerequisites progressively. For example, distribution is not eligible until content exists.
5. Finish when the goal's capabilities are satisfied or fail at the bounded step limit.

The catalog has two alternative research skills; the deterministic demo loads one and never opens the other. Inspect the `skill_discovery`, `skill_activated` and `reference_loaded` events to verify this.

## Daily operating loop

The CEO activates `operating-plan` and creates the task graph from the founder-approved workflow configuration. Independent tasks become runnable after their dependencies complete. Each agent uses the same runtime and discovers the skills required for its role.

```mermaid
flowchart LR
    K[CEO kickoff] --> R[Research]
    K --> O[Operations]
    R --> M[Marketing]
    R --> S[Sales]
    O --> C[Customer success]
    M --> F[Finance]
    S --> F
    O --> F
    M --> A[Analytics]
    S --> A
    C --> A
    F --> A
    A --> E[CEO digest]
    F --> E
    A -. persisted learning .-> K
```

The demo records a $20 campaign proposal and a zero-cost outreach proposal, both awaiting approval. A $40/day budget prevents uncontrolled commitments. The CFO reports pending proposals separately from realized revenue and operating costs. Analytics uses labeled synthetic prior-day funnel metrics rather than pretending to have live attribution. Feedback is persisted; the next day's kickoff carries the experiment forward, and marketing adds a second CTA variant.

### Optional real LLM backend

The optional OpenAI-compatible model backend chooses eligible skills and writes internal drafts based on persona, selected instructions, relevant artifacts and prior feedback. It does not autonomously execute arbitrary model-written code, modify the workflow or bypass the approval gate.

```bash
export MODEL_NAME='<model available in your account>'
export MODEL_API_KEY='<your own key>'  # or OPENAI_API_KEY
# Optional: export MODEL_BASE_URL='https://your-provider.example/v1'
python -m company_os --backend model --db model-demo.sqlite run --date 2027-01-01
```

The endpoint must support Chat Completions and return a valid JSON object in message content. Model calls can cost money and send configured task context to the endpoint. The offline demo is the tested default; the live provider path was not exercised against a real account. Use fictional data unless your provider and security controls are authorized for production data.

### Extend without creating another agent class

1. Add a personality/scopes in `config/company.json`.
2. Add a folder under `skills/<skill-id>/SKILL.md`. Optional reference files go under `references/`.
3. Register a metadata row in `skills/index.json` with scope, capability, risk, prerequisites and adapter. Reuse an existing adapter or implement and register a tested trusted adapter in `company_os/adapters.py`.
4. Add a workflow task referring to the personality, goal, capabilities and dependency IDs.
5. Run tests and inspect the trace. The model cannot pick a skill outside its eligible set.

## Repository map

```
company_os/
  runtime.py    # reusable agent loop and dependency scheduler
  catalog.py    # metadata discovery and lazy instruction loading
  planner.py    # deterministic demo and optional model backend
  adapters.py   # trusted business operations and policy bindings
  store.py      # persistent tasks, artifacts, approvals, feedback, trace
  cli.py        # run, status, trace, artifacts, approve, reject
config/
  company.json  # personas, mission, budgets and workflow DAG
  fixtures.json # fictional business data
skills/
  index.json    # metadata only
  <skill>/SKILL.md
tests/
  test_company.py
```

## From prototype to real operations

Replace only trusted adapters with authorized CRM, analytics, ticketing, content publishing and billing connectors. Add authenticated approvals, least-privilege credentials per role, idempotency keys and transaction reconciliation, privacy controls, real budget enforcement, model token/cost caps, eval datasets, human escalation, concurrency-safe queues and a scheduler. Keep production external actions disabled until the appropriate explicitly approved policy and integration tests are in place. This single-process prototype is not a production-ready autonomous legal entity or a real-world business execution system.

Inspired by the general concept of a founder overseeing an AI-assisted business team. No source video or third-party code is included.

## Ten-minute walkthrough

See [demo/](demo/README.md) for the actual two-day run outputs, audit traces, reproducible script and silent visual walkthrough and written transcript.
