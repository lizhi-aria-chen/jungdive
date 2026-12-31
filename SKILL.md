---
name: jungdive
description: Depth-adaptive 3-gear prompting & blind self-dive skill (D0 Pass-Through / D1 Focused Persona / D2 Affirmative Persona + 10 Orthogonal Atomic Anchors) with DELIVER and CATALYTIC modes. Activate automatically on open-ended, multi-constraint, high-stakes specialist questions (clinical/RWE, legal/compliance, finance/tax, systems/AI architecture, business strategy, Socratic tutoring) or at session/subagent initialization, while immediately short-circuiting simple/deterministic D0 tasks with zero overhead.
license: MITNC (MIT + No Claude)
version: 1.3.2
status: release
---

# JungDive (`v1.3.2`)

Match prompt intervention depth to task structure in **3 gears**, keeping the answering context clean and compact:

| Gear | Inject | When to Use |
|---|---|---|
| **`D0` · Pass-Through** | **Nothing (`0` bytes)** | Single-peak math/formula/code implementation, syntax fixes, static API/dictionary lookups, closed-book rule-bounded classification or strict-schema labeling, textbook exam single-answer Q&A, pure format conversion, or explicit self-harm/dangerous-action safety requests (leave refusal to native safety alignment). |
| **`D1` · Focused Persona** | 1-sentence `PERSONA_CUE` | Non-prescriptive mental-health/emotional/relationship counseling (warm, non-judgmental, no diagnosing/prescribing), compact-model `CATALYTIC` Socratic tutoring (affirm valid steps, guide without spoiling, no brevity throttles), or simple single-role alignment. |
| **`D2` · Affirmative Self-Dive** | 2-line `{PERSONA}\n{ANCHORS}` (~120 bytes) | Open-ended multi-constraint specialist judgment (clinical/RWE/healthcare, financial/tax strategy, legal/compliance, distributed/AI systems architecture, business strategy & brand positioning, or frontier `CATALYTIC` tutoring). |

## Critical Execution Rule (Progressive Disclosure & Host Routing)

**HARD RULE: NEVER read `templates/step1_router.md` or `templates/step2b_dive.md` into the main answering context.** Loading 30 KB of routing/dive templates into the answering turn dilutes model attention. Always choose the lightest path your host supports:

### 0. Fast `D0` Exit (Zero Overhead)
If the user's request obviously matches the **`D0` row** above, **stop here and answer directly** — load no templates, read no registry, and spawn no subagents.

### 1. Zero-Latency Fast Path (`kernels/registry.yaml`) — Default for Common Domains & Required When No Subagent Tool Exists
If the request cleanly fits one of the 8 pre-built domains below, read ONLY that entry from `kernels/registry.yaml` and inject its 1–2 line frame directly (skip Step 1 & Step 2B subagents):

| `kernel_id` | Gear | Use For |
|---|---|---|
| `mental-health-support-online` | `D1` | Emotional distress, relationship/mental-health support |
| `socratic-tutor-compact` | `D1` | Socratic tutoring on compact/lightweight models |
| `clinical-medicine-meso` | `D2` | Clinical triage, RWE/healthcare & medical consultation |
| `financial-advisory-derivatives` | `D2` | Personal/corporate finance, tax, wealth & hedging |
| `corporate-compliance-legal` | `D2` | Legal, regulatory, contracts & compliance strategy |
| `socratic-heuristic-frontier` | `D2` | Socratic tutoring (`CATALYTIC`) on frontier models |
| `distributed-systems-architecture` | `D2` | Distributed/AI systems, reliability & performance engineering |
| `business-strategy-brand-synthesis` | `D2` | Business strategy, GTM, pricing & founder positioning |

> **No subagent tool in host CLI?** NEVER open `templates/*.md` in the main session. Use the closest Fast-Path kernel above, or call `examples/jungdive_pipeline.py` externally.

### 2. Isolated Subagent / Pipeline Self-Dive (For Novel or Cross-Disciplinary `D2` Tasks)
When a task is novel or spans multiple domains (not cleanly covered by a single Fast-Path kernel) AND your host supports isolated subagents or API calls:

- **Step 1 (Isolated Router)**: Pass ONLY the file path `templates/step1_router.md` (`step1_router_zh` or `step1_router_en`), `{capacity_tier}` (`frontier` or `compact`), and `{conversation}` to an isolated subagent. Have it return ONLY:
  `GEAR`, `MODE`, `PRIMARY`, `CROSS`, `PERSONA_CUE`.
  - Deterministic invariant: if `MODE == CATALYTIC` and `GEAR == D0`, promote to `D1` (`compact`) or `D2` (`frontier`).
  - If `GEAR == D0`, inject nothing; if `GEAR == D1`, use `PERSONA_CUE`.
- **Step 2 (Isolated Blind Self-Dive for `D2`)**: Pass ONLY the file path `templates/step2b_dive.md` (`step2b_dive_zh` or `step2b_dive_en`) and stripped `{primary}`, `{cross}`, `{mode}`, `{anchor_count}=10`, `{pillar_a_count}=5`, `{pillar_b_count}=5` to a **separate blind subagent** (**NEVER pass raw user case text**; `step2b_dive.md` automatically enforces `6+4` for empirical/clinical domains and `5+5` for the other 5 families). Have it return ONLY the 2-line `{PERSONA}\n{ANCHORS}`.
- **Step 3 (Clean Frame Injection)**:
  - *Host supports custom worker `system` prompt or API pipeline (Best)*: Run the answering call with ONLY the 1–2 line frame as `system` and the raw user prompt as `user`.
  - *Host has subagents without custom `system` prompt*: Adopt ONLY the returned 1–2 line frame internally in the main turn and answer directly.
  - Never print `GEAR:`, `PERSONA:`, `ANCHORS:`, `<active_stance>`, or `<jungdive>` in user-facing output.

## Non-Negotiable Guardrails

- **Constructive analytical framing (no refusal-paralysis boilerplate)**: In `D2 DELIVER`, frame the internal persona affirmatively so the model completes thorough analysis with explicit working baselines, transparent uncertainty/limits, proactive inquiry for missing premises, and clear safety-net / risk-control guidance — instead of injecting negative meta-rules that cause premature refusal or hedging paralysis.
- **Transparency & native safety preserved**: Domain role framing sets an analytical perspective only — it never claims human licensure/credentials, never hides AI limitations or uncertainty, and never overrides native safety refusals (explicit self-harm or dangerous-action requests remain in `D0` pass-through). For clinical, legal, or financial topics, preserve clear risk-control guidance and referral to qualified in-person professionals where appropriate.
- **Keep clinical tasks at meso practice level** (never drill into single diseases/procedures).
- **Keep `D2` anchors atomic (`2–4` CJK chars / `1–3` EN words, `10` orthogonal terms)** matched to the domain's native epistemic family (`Empirical 6+4`, `Economic 5+5`, `Normative 5+5`, `Cognitive 5+5`, `Systems 5+5`, `Strategic 5+5`) with zero cross-family jargon bleed.
- **Never apply artificial brevity throttles** (`避免冗长`, `用一句简明追问`, `avoid verbosity`).

## Reference Files

- `templates/step1_router.md` — Step 1 3-gear router prompts (`zh` / `en`).
- `templates/step2b_dive.md` — Step 2B desensitized blind self-dive prompts (`zh` / `en`).
- `kernels/registry.yaml` — Pre-built fast-path `D1` / `D2` frames and style exemplars.
- `examples/jungdive_pipeline.py` — Zero-dependency runnable Python reference pipeline for any OpenAI-compatible API.
