# Theory Generation Rules

Proven patterns for generating improvement hypotheses across any domain.

## Performance Rules

| ID | Rule | When to Apply |
|----|------|---------------|
| P1 | Algorithm optimization | O(n²) or worse detected |
| P2 | Caching/memoization | Repeated identical computations |
| P3 | Parallelization | Independent tasks running sequentially |
| P4 | Lazy loading | Resources loaded before needed |
| P5 | Connection pooling | New connection per request |
| P6 | Query optimization | N+1 queries, full table scans |
| P7 | Batch processing | Many small operations |
| P8 | Data structure optimization | Wrong structure for access pattern |
| P9 | I/O reduction | Unnecessary disk/network calls |
| P10 | Memory optimization | Excessive allocations, leaks |

## Quality Rules

| ID | Rule | When to Apply |
|----|------|---------------|
| Q1 | Input validation | Untrusted input without checks |
| Q2 | Error handling | Silent failures, swallowed errors |
| Q3 | Edge case coverage | Missing boundary conditions |
| Q4 | Test coverage | Untested code paths |
| Q5 | Type safety | Dynamic typing causing runtime errors |
| Q6 | Defensive programming | Assumptions without verification |
| Q7 | Idempotency | Non-idempotent operations |
| Q8 | Atomicity | Multi-step operations that can partially fail |

## Cost Rules

| ID | Rule | When to Apply |
|----|------|---------------|
| C1 | Redundancy elimination | Duplicate computations or storage |
| C2 | Compression | Large payloads, verbose formats |
| C3 | Resource sizing | Over-provisioned resources |
| C4 | Cache to avoid recompute | Expensive repeated calculations |
| C5 | Efficient data structures | Heavy structures for simple data |
| C6 | Connection reuse | New connections per operation |
| C7 | Request batching | Many small API calls |
| C8 | TTL optimization | Cache entries expiring too early/late |

## Architecture Rules

| ID | Rule | When to Apply |
|----|------|---------------|
| A1 | Decoupling | Tight coupling between components |
| A2 | Abstraction layers | Missing abstraction for repeated patterns |
| A3 | Interface design | Leaky abstractions |
| A4 | Module boundaries | Unclear ownership, circular deps |
| A5 | Dependency management | Unnecessary dependencies |
| A6 | Event-driven | Polling instead of events |
| A7 | Statelessness | Stateful services that could be stateless |
| A8 | API versioning | Breaking changes without versioning |

## Robustness Rules

| ID | Rule | When to Apply |
|----|------|---------------|
| R1 | Timeout handling | No timeouts on external calls |
| R2 | Retry logic | No retry on transient failures |
| R3 | Fallback mechanisms | Single point of failure |
| R4 | Circuit breakers | Cascading failures possible |
| R5 | Health checks | No way to detect unhealthy state |
| R6 | Graceful degradation | All-or-nothing behavior |
| R7 | Rate limiting | No protection against overload |
| R8 | Observability | No metrics, logs, or traces |

## Prompt/Skill Optimization Rules

| ID | Rule | When to Apply |
|----|------|---------------|
| S1 | Shorter is better | Redundant instructions |
| S2 | Decision trees | Complex routing logic |
| S3 | Concrete examples | Abstract instructions only |
| S4 | Common mistakes | Known failure modes |
| S5 | Output templates | Inconsistent formatting |
| S6 | Progressive disclosure | Too much context at once |
| S7 | Activation criteria | Unclear when to use |
| S8 | Think-before-acting | Rushed decisions |

## Theory Quality Checklist

A good theory must:
- [ ] Be testable (can we measure if it works?)
- [ ] Be isolatable (can we test it independently?)
- [ ] Be specific (what exactly changes?)
- [ ] Have a clear hypothesis (why should it improve?)
- [ ] Have a clear success criterion (how do we know it worked?)
- [ ] Not break any constraints (what must not break?)
