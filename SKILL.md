---
name: jungdive
description: Depth-adaptive 3-gear prompting & blind self-dive skill (D0 Pass-Through / D1 Focused Persona / D2 Affirmative Persona + 10 Orthogonal Atomic Anchors) with DELIVER and CATALYTIC modes. Use at session or subagent initialization to match prompt depth to task uncertainty, skip simple/closed-rule tasks cleanly (D0), and inject compact frames without bloating the answering context.
license: MITNC (MIT + No Claude)
version: 1.3.0
status: release
---

# JungDive (`v1.3.0`)

Match prompt intervention depth to task structure in **3 gears**, keeping the answering context clean and compact:

| Gear | Inject | When to Use |
|---|---|---|
| **`D0` · Pass-Through** | **Nothing (`0` bytes)** | Single-peak math/formula/code implementation, syntax fixes, static API/dictionary lookups, closed-book rule-bounded classification or strict-schema labeling, textbook exam single-answer Q&A, pure format conversion, or explicit self-harm/dangerous-action safety requests (leave refusal to native safety alignment). |
| **`D1` · Focused Persona** | 1-sentence `PERSONA_CUE` | Non-prescriptive mental-health/emotional/relationship counseling (warm, non-judgmental, no diagnosing/prescribing), compact-model `CATALYTIC` Socratic tutoring (affirm valid steps, guide without spoiling, no brevity throttles), or simple single-role alignment. |
| **`D2` · Affirmative Self-Dive** | 2-line `{PERSONA}\n{ANCHORS}` (~120 bytes) | Open-ended multi-constraint specialist judgment (clinical/healthcare triage & consultation, financial/tax strategy, legal/compliance, distributed/AI systems architecture, business strategy & brand positioning, or frontier `CATALYTIC` tutoring). |

## Critical Execution Rule (Progressive Disclosure)

**NEVER keep full routing/dive template files inside the final answering context.** Mixing long instruction templates into the answering turn dilutes model attention. Always produce ONLY the final compact 1–2 line frame in isolation, then pass ONLY that frame to the answering call:

1. **Subagent / Pipeline Mode (Recommended)**:
   - **Step 1 (Route)**: Run an isolated call using `templates/step1_router.md` (`step1_router_zh` or `step1_router_en`) with `{capacity_tier}` (`frontier` or `compact`) and `{conversation}`.
     - Deterministic invariant: if `MODE == CATALYTIC` and `GEAR == D0`, promote to `D1` (`compact`) or `D2` (`frontier`).
   - **Step 2 (Build Frame)**:
     - `D0` → inject nothing (exact bare prompt).
     - `D1` → inject `PERSONA_CUE`.
     - `D2` → run an isolated blind call using `templates/step2b_dive.md` (`step2b_dive_zh` or `step2b_dive_en`) passing **ONLY** stripped `{primary}`, `{cross}`, `{mode}`, `{anchor_count}=10`, `{pillar_a_count}=5`, `{pillar_b_count}=5` (never pass raw case text). Join parsed `{PERSONA}\n{ANCHORS}`.
   - **Step 3 (Inject Cleanly)**: Pass the compact 1–2 line frame as the worker/subagent `system` prompt (or, if the host CLI cannot set `system`, wrap ONLY those 2 lines in a minimal `<active_stance>` tag after dropping the skill docs). Never print `GEAR:`, `PERSONA:`, `ANCHORS:`, or `<jungdive>` in user-facing output.
2. **Zero-Latency Fast Path**:
   - For common domains, pick a pre-built 2-line frame directly from `kernels/registry.yaml` (`d1_focused_personas` or `d2_fast_path_kernels`) and inject it directly.

## Non-Negotiable Guardrails

- **Zero defensive `BOUNDARY` disclaimers in `D2 DELIVER`** (never write `绝不臆断`, `never over-assert`, `withhold certainty`); use an affirmative real profession title that completes thorough analysis with explicit baselines while proactively asking for missing premises.
- **Keep clinical tasks at meso practice level** (never drill into single diseases/procedures).
- **Keep `D2` anchors atomic (`2–4` CJK chars / `1–3` EN words, `10` orthogonal terms)** matched to the domain's native epistemic family (`Empirical 6+4`, `Economic 5+5`, `Normative 5+5`, `Cognitive 5+5`, `Systems 5+5`, `Strategic 5+5`) with zero cross-family jargon bleed.
- **Never apply artificial brevity throttles** (`避免冗长`, `用一句简明追问`, `avoid verbosity`).

## Reference Files

- `templates/step1_router.md` — Step 1 3-gear router prompts (`zh` / `en`).
- `templates/step2b_dive.md` — Step 2B desensitized blind self-dive prompts (`zh` / `en`).
- `kernels/registry.yaml` — Pre-built fast-path `D1` / `D2` frames and style exemplars.
- `examples/jungdive_pipeline.py` — Zero-dependency runnable Python reference pipeline for any OpenAI-compatible API.
