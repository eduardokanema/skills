---
name: integration-tdd
description: >
  Build integrations with external APIs or services using a disciplined TDD loop:
  research docs and auth, probe real endpoints to capture exact request/response shapes,
  write fixture-backed integration tests, implement the code until tests pass, then verify
  against the live endpoint. Works one endpoint at a time while keeping the full surface
  area in view. Language and framework agnostic. Use when the user asks to integrate a new
  API, add an integration layer, implement a connector, or build a client for an external
  service.
---

# Integration TDD

Build an integration end-to-end using a repeating research → probe → red → green → verify
loop, one endpoint at a time.

---

## Phase 0 — Map the surface

Before touching a single endpoint, build a complete map so every iteration is informed by
the whole picture.

1. **Understand the task** — identify the service, the capabilities required, and any
   constraints (auth method, rate limits, sandbox vs prod, data sensitivity).
2. **Find the documentation** — fetch the official API reference. Capture: base URL, auth
   scheme, pagination style, error envelope format, versioning strategy, sandbox details.
3. **Scan existing code** — search the repo for the service name, existing clients, SDK
   imports, env var references, or config entries that suggest prior work.
4. **List all endpoints** needed, in dependency order (auth before resources, create before
   read/update, etc.).
5. **Identify env vars** — list every credential and config value the integration needs.

Output this map before proceeding:

```
Integration: <service name>
Auth:        <scheme — API key / Bearer / OAuth2 / HMAC / Basic / etc.>
Base URL:    <url>
Sandbox:     <url, or "use header X-Sandbox: true", or "none">

Endpoints (in order):
  1. POST /auth/token      — obtain access token
  2. GET  /widgets         — list widgets (paginated)
  3. POST /widgets         — create widget
  ...

Env vars required: SERVICE_API_KEY, SERVICE_BASE_URL, ...
Existing code:     <file(s) or "none">
```

If auth or base URL cannot be determined, stop and ask before continuing.

---

## Phase 1 — Probe (per endpoint)

Make a real call to understand the exact wire format. Use sandbox, staging, or test mode
whenever available. **Never create, modify, or delete real production data.**

### Verify auth first

Before probing any data endpoint:

```bash
curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: Bearer $SERVICE_API_KEY" \
  "$SERVICE_BASE_URL/some-safe-read-endpoint"
```

A 200 or 404 means auth is working. A 401 or 403 means stop — report the error and ask
for credentials before continuing.

### Probe the endpoint

```bash
curl -s -X <METHOD> "$SERVICE_BASE_URL/<path>" \
  -H "Authorization: <scheme> $TOKEN" \
  -H "Content-Type: application/json" \
  -d '<minimal valid payload if POST/PUT>' \
  | jq .
```

Capture and record:
- HTTP status code
- Full response body (success case)
- Error response body (send a bad request to reveal the error schema)
- Relevant headers (`X-RateLimit-*`, `Location`, `X-Request-Id`, cursor fields, etc.)

The live response is the **authoritative shape** for fixtures. Documentation is a guide,
not a contract.

---

## Phase 2 — Red (per endpoint)

Write a failing test before writing any implementation code.

### Save fixtures

Store the captured responses as fixture files:

```
<test-dir>/fixtures/<service>/<endpoint-name>-response.<ext>
<test-dir>/fixtures/<service>/<endpoint-name>-request.<ext>   # if POST/PUT
```

Use the project's existing test directory convention (`tests/`, `spec/`, `__tests__/`,
`test/`, etc.). Match the file format already in use (JSON, YAML, etc.).

**Scrub all real data before saving**: replace PII and secrets with clearly fake values
(`"user_id": "test-user-123"`, `"email": "test@example.invalid"`, `"token": "tok_test_xxx"`).

### Write the test

Follow the project's existing test framework and conventions. The test structure should be:

```
Arrange — load the fixture as the mocked HTTP response
Act     — call the integration client / function
Assert  — verify shape, types, and semantics (not exact fixture values)
```

What to assert:
- Required fields are present
- Fields have correct types (string, number, boolean, datetime, etc.)
- Monetary/decimal values are not floats
- Enum fields only hold documented values
- Paginated responses expose the expected cursor or `has_more` field
- Error responses from the service raise a typed, catchable exception — not a raw dict

Run the test suite — confirm the new test **fails** before writing any code.

---

## Phase 3 — Green (per endpoint)

Implement the minimum code needed to make the test pass.

Implementation must cover:

- A client entry point (class, module, or function) that reads base URL and credentials
  from env vars — never hardcoded
- Auth header/param injection in one place, not repeated per call
- Request serialisation that matches the probed payload shape
- Response deserialisation into the project's idiomatic type (struct, class, object, record)
- HTTP error → typed exception mapping (`4xx` → client error, `5xx` → server error)
- Retry logic only if the service documents it as expected behaviour (e.g. 429 + `Retry-After`)

Implement only what the current test requires. Do not add other endpoints, helpers, or
abstractions yet.

Run the test — confirm it is **green**.

---

## Phase 4 — Verify (per endpoint)

Run a real call through the implementation (not just the mock):

```bash
# Use whatever runtime the project uses
SERVICE_API_KEY=... SERVICE_BASE_URL=... <run-command> <verify-script>
```

The verify script calls the integration with a safe, reversible action (a read, or a write
to a sandbox). It should:
- Not raise or throw
- Print the result
- Show that the response shape matches the fixture

If verification fails: fix the implementation, re-run the unit test, re-run verification.
Do not move to the next endpoint until this passes.

Remove the verify script after it succeeds.

---

## Phase 5 — Repeat

Return to Phase 1 for the next endpoint in the map. Carry forward:

- The proven auth setup (do not re-probe it)
- Any shared base client code (extend rather than duplicate)
- The fixture naming convention already established
- The error type hierarchy (add subtypes as new error shapes appear)

After all endpoints are complete, run the full integration test suite:

```bash
<project test command> <integration test path>
```

All tests must pass before declaring the integration done.

---

## Rules

**Authorization**
- Always read credentials from env vars — never hardcode them.
- Verify auth succeeds before probing data endpoints.
- Prefer sandbox/test mode for all probing and verification.
- If only prod exists, use read-only endpoints; never write real data during probing.

**Fixtures**
- Scrub PII and secrets before saving. If a live response contains real data, redact it.
- Do not commit credentials or tokens in any fixture or script.
- Tests must run fully offline — all HTTP calls mocked via fixtures.

**Scope**
- One endpoint per iteration. Do not implement N+1 until N is verified.
- No caching, retries, or pagination helpers unless the current endpoint requires them.
- No shared abstraction until at least two endpoints duplicate the same pattern.

**When blocked**
- Auth fails → stop, report the exact error, ask for credentials/setup.
- Docs contradict live behaviour → trust the live response; note the discrepancy.
- Sandbox unavailable and prod would write real data → stop and ask before probing.
- Test passes but verify fails → fixture is stale; re-probe and update it.

---

## Output per endpoint

```
Endpoint N/M: <METHOD> /<path>
  Auth:    verified
  Probe:   HTTP <status> — <N> fields captured
  Fixture: <path to fixture file>
  Test:    <test file> — passing
  Verify:  live call matches fixture shape
```

After all endpoints:

```
Integration complete: <service>
  Endpoints: N implemented, N verified
  Tests:     all passing
  Files:     <list of created files>
```
