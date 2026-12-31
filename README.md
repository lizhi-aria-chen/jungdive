# JungDive (`jungdive`)

Depth-adaptive 3-gear prompting and blind self-dive skill for AI agents and LLM pipelines.

- **Version**: `1.3.0`
- **Format**: Pure declarative [Agent Skills](https://agentskills.io) (`SKILL.md` + on-demand `templates/` + `kernels/registry.yaml`, zero hidden scripts or network calls)
- **License**: `MITNC` (MIT + No Claude exclusion — see [LICENSE](LICENSE))

> Verified across 10+ public benchmarks (clinical/RWE, legal, finance, Socratic tutoring, systems architecture, business strategy, and closed-rule QA) on both frontier and compact open-weight models — deepening multi-constraint specialist judgment while leaving single-answer tasks untouched (`D0`).

---

## What It Actually Does

Simple or rule-bounded query → **`D0` Pass-Through (`0` bytes injected)**:

```text
$ python examples/jungdive_pipeline.py --model deepseek-chat --lang zh --tier compact --query "1 + 1 = ?"
[jungdive] {"gear": "D0", "mode": "DELIVER", "system_prompt": ""}
1 + 1 = 2
```

Open-ended specialist query → **`D2` Blind Self-Dive (isolated 2-line frame injected cleanly)**:

```text
$ python examples/jungdive_pipeline.py --model deepseek-chat --lang en --tier frontier \
    --query "How should we structure a cross-border clinical trial bridge strategy when 90% of Phase 3 patients were non-Asian?"

[jungdive] {"gear": "D2", "mode": "DELIVER",
  "primary": "cross-border clinical trial strategy",
  "cross": "regulatory science and biostatistics",
  "system_prompt": "You are an experienced board-certified physician and clinical trial strategy consultant ...
Bayesian updating, tail risk, residual analysis, counterfactual causality, sparse inference, confirmation boundary, multi-region feasibility, site activation, regulatory harmonization, estimand framework"}
```

---

## How It Works

JungDive matches prompt depth to task structure instead of injecting heavy instructions on every turn:

| Gear | Injected Frame | When Used |
|---|---|---|
| **`D0` · Pass-Through** | Nothing (`0` bytes) | Single-peak math/formula code, syntax fixes, static API lookups, closed-book rule classification / strict JSON labeling, textbook Q&A, pure formatting, or explicit safety refusal requests |
| **`D1` · Focused Persona** | 1-line `PERSONA_CUE` | Supportive counseling (empathy + strict scope boundaries), compact-model Socratic tutoring (`CATALYTIC`), or simple single-role tone alignment |
| **`D2` · Affirmative Self-Dive** | 2-line `{PERSONA}\n{ANCHORS}` (~120 bytes) | Open-ended multi-constraint specialist tasks across 6 native domains: clinical/empirical, finance/tax, legal/compliance, Socratic/catalytic, software/AI systems, and business strategy/brand |

> **Important engineering note**: Keep `templates/` out of the main answering prompt. Run Step 1 / Step 2B in an isolated sub-call (or pick a 2-line fast-path kernel from `kernels/registry.yaml`) and inject **only** the compact 1–2 line result cleanly into `system` (or a minimal `<active_stance>` wrapper).

---

## Installation

### Agent CLIs (OpenCode, Codex CLI, Cursor, Gemini CLI, Belay, OpenClaw)

```bash
# Via skills.sh
npx skills add lizhi-aria-chen/jungdive
```

Or copy this folder directly into your CLI's skills directory (e.g., `~/.agents/skills/jungdive/` or your workspace's `skills/jungdive/`).

### Using Inside an Agent CLI Chat

Once installed, trigger it on complex specialist tasks (or let your agent load `SKILL.md` automatically at session/subagent start):

```text
Use the jungdive skill to analyze our multi-region clinical trial bridging strategy
(run routing/dive in a subagent and inject only the final 2-line frame).
```

For zero latency in common domains, name a fast-path kernel from `kernels/registry.yaml` directly (e.g., `clinical-medicine-meso`, `distributed-systems-architecture`, `business-strategy-brand-synthesis`).

---

## Quick Start (Runnable Example)

`examples/jungdive_pipeline.py` uses **only the Python standard library** (`Python 3.10+`, zero `pip install`) and works with any OpenAI-compatible API (OpenAI, DeepSeek, Qwen, OpenRouter, Ollama, vLLM, etc.).

### 1. Offline Dry Run (Verify Setup Without an API Key)

```bash
python examples/jungdive_pipeline.py \
  --dry-run --lang en \
  --query "Design a multi-region payment ledger with offline retries"
```

### 2. Full Live Pipeline (`D0 / D1 / D2` Auto-Routing + Blind Self-Dive)

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"   # or DeepSeek / Ollama / vLLM URL

python examples/jungdive_pipeline.py \
  --model gpt-4o \
  --lang en \
  --tier frontier \
  --query "How should we structure a cross-border clinical trial bridge strategy when 90% of Phase 3 patients were non-Asian?"
```

For lightweight / open-weight models (`--tier compact`, `--lang zh`):

```bash
python examples/jungdive_pipeline.py \
  --model deepseek-chat \
  --lang zh \
  --tier compact \
  --query "65岁慢性肾病患者突发胸闷气短，夜间不能平卧，该如何紧急评估与处理？"
```

### 3. Zero-Latency Fast Path (`kernels/registry.yaml`)

Skip Step 1 & Step 2B calls and inject a pre-built 2-line kernel directly:

```bash
python examples/jungdive_pipeline.py \
  --model deepseek-chat \
  --lang zh \
  --fast-path distributed-systems-architecture \
  --query "如何设计一个高并发秒杀库存扣减与超卖兜底方案？"
```

Available fast-path IDs in `kernels/registry.yaml`:
- `D1`: `mental-health-support-online`, `socratic-tutor-compact`
- `D2`: `clinical-medicine-meso`, `financial-advisory-derivatives`, `corporate-compliance-legal`, `socratic-heuristic-frontier`, `distributed-systems-architecture`, `business-strategy-brand-synthesis`

---

## Repository Layout

```text
jungdive/
├── SKILL.md                      # Lean skill entry point (~4.5 KB, progressive disclosure)
├── templates/
│   ├── step1_router.md           # Step 1 3-gear router templates (ZH / EN)
│   └── step2b_dive.md            # Step 2B desensitized blind self-dive templates (ZH / EN)
├── kernels/
│   └── registry.yaml             # Pre-built D1/D2 fast-path kernels & 6 domain exemplars
├── examples/
│   └── jungdive_pipeline.py      # Zero-dependency runnable Python reference pipeline
├── README.md
└── LICENSE                       # MITNC
```

---

## Author

Built by **Lizhi (Aria) Chen** (Altimetria) — working at the intersection of Real-World Evidence (RWE), Pharma CXO operations, and AI agent workflows.
