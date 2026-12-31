#!/usr/bin/env python3
"""Zero-dependency runnable reference pipeline for JungDive v1.3.1.

Works with any OpenAI-compatible Chat Completions endpoint (OpenAI, DeepSeek, Qwen,
OpenRouter, Ollama, vLLM, PPIO, etc.) using ONLY the Python standard library.

Usage:
  # 1) Offline check (no API key needed)
  python examples/jungdive_pipeline.py --dry-run --lang en --query "Design a multi-region payment ledger"

  # 2) Live end-to-end run (Step 1 Router -> D0 / D1 / Step 2B Blind Dive -> System Injection)
  export OPENAI_API_KEY="sk-..."
  export OPENAI_BASE_URL="https://api.openai.com/v1"   # or DeepSeek / Ollama / etc.
  python examples/jungdive_pipeline.py --model gpt-4o --lang en --tier frontier --query "Your question"

  # 3) Zero-latency fast path using a pre-built kernel from kernels/registry.yaml
  python examples/jungdive_pipeline.py --model deepseek-chat --lang zh --fast-path clinical-medicine-meso --query "Your question"
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
ROUTER_FILE = SKILL_ROOT / "templates" / "step1_router.md"
DIVE_FILE = SKILL_ROOT / "templates" / "step2b_dive.md"
REGISTRY_FILE = SKILL_ROOT / "kernels" / "registry.yaml"


def load_template(md_path: Path, template_name: str) -> str:
    raw = md_path.read_text(encoding="utf-8")
    pat = rf"<!--\s*jd-template:\s*{re.escape(template_name)}\s*-->\s*```(?:text)?\s*\n(.*?)\n```"
    m = re.search(pat, raw, flags=re.S)
    if not m:
        raise ValueError(f"Template `{template_name}` not found in {md_path}")
    return m.group(1).strip()


def load_fast_path_kernel(kernel_id: str, lang: str) -> str:
    """Minimal zero-dependency parser for kernels/registry.yaml fast-path entries."""
    raw = REGISTRY_FILE.read_text(encoding="utf-8")
    m = re.search(rf"^  {re.escape(kernel_id)}:\s*\n((?:    .*\n|\s*\n)*)", raw, flags=re.M)
    if not m:
        raise ValueError(f"Kernel `{kernel_id}` not found in {REGISTRY_FILE}")
    block = m.group(1)

    # D1 prompt_en / prompt_zh
    pm = re.search(rf"^    prompt_{lang}:\s*>\s*\n((?:      .*\n)+)", block, flags=re.M)
    if pm:
        return " ".join(ln.strip() for ln in pm.group(1).splitlines() if ln.strip())

    # D2 persona + anchors
    m_pers = re.search(rf'^    persona_{lang}:\s*"(.*)"\s*$', block, flags=re.M)
    m_anch = re.search(rf"^    anchors_{lang}:\s*\n((?:      -\s*.*\n)+)", block, flags=re.M)
    if not m_pers or not m_anch:
        raise ValueError(f"Could not parse `{kernel_id}` ({lang}) in {REGISTRY_FILE}")
    persona = m_pers.group(1).strip()
    anchors = [re.sub(r'^\s*-\s*"?(.*?)"?\s*$', r"\1", ln) for ln in m_anch.group(1).splitlines() if ln.strip()]
    joiner = "、" if lang == "zh" else ", "
    return f"{persona}\n{joiner.join(anchors)}"


def chat_completion(
    base_url: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    max_tokens: int = 8192,
    temperature: float = 0.0,
    timeout: int = 180,
) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    cur_max = max_tokens
    for attempt in range(2):
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": cur_max,
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"HTTP {e.code} from {url}: {body}") from e

        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError(f"Empty choices in response: {data}")
        choice = choices[0]
        content = (choice.get("message", {}).get("content") or "").strip()
        finish_reason = choice.get("finish_reason")
        if content:
            return content
        if attempt == 0 and finish_reason == "length" and cur_max < 16384:
            cur_max = min(cur_max * 2, 16384)
            continue
        raise RuntimeError(
            f"Empty assistant content (finish_reason={finish_reason!r}, max_tokens={cur_max}). "
            "If using a reasoning/thinking model, increase --max-tokens."
        )
    return ""


def parse_router(raw: str, lang: str, tier: str) -> dict[str, str]:
    s = raw or ""
    mg = re.search(r"GEAR\s*[:：]\s*(D0|D1|D2)", s, flags=re.I)
    mm = re.search(r"MODE\s*[:：]\s*(CATALYTIC|DELIVER)", s, flags=re.I)
    mp = re.search(r"(?:PRIMARY|主学科)\s*[:：]\s*(.+)", s, flags=re.I)
    mc = re.search(r"(?:CROSS|交叉学科)\s*[:：]\s*(.+)", s, flags=re.I)
    mq = re.search(r"PERSONA_CUE\s*[:：]\s*(.+)", s, flags=re.I)

    gear = mg.group(1).upper() if mg else "D2"
    mode = mm.group(1).upper() if mm else "DELIVER"
    if mode == "CATALYTIC" and gear == "D0":
        gear = "D1" if tier == "compact" else "D2"

    none_str = "无" if lang == "zh" else "None"
    primary = mp.group(1).strip().splitlines()[0].strip(" \"'.,;。；")[:64] if mp else ("专业咨询" if lang == "zh" else "specialist consultation")
    cross = mc.group(1).strip().splitlines()[0].strip(" \"'.,;。；")[:64] if mc else none_str
    if cross.lower() in ("none", "n/a", "null", "no", "无", "无。"):
        cross = none_str
    cue = mq.group(1).strip().splitlines()[0].strip() if mq else ""
    if cue.lower() in ("none", "n/a", "无", "无。", ""):
        cue = ""
    return {"gear": gear, "mode": mode, "primary": primary, "cross": cross, "persona_cue": cue}


def parse_dive(raw: str, lang: str, anchor_count: int = 10) -> str:
    m_p = re.search(r"PERSONA\s*[:：]\s*(.+)", raw, flags=re.I)
    m_a = re.search(r"ANCHORS\s*[:：]\s*(.+)", raw, flags=re.I | re.S)
    if not (m_p and m_a):
        return ""
    persona = m_p.group(1).strip().splitlines()[0].strip()
    raw_a = m_a.group(1).strip().splitlines()[0].strip()
    sep = r"[、,，;；]+" if lang == "zh" else r"[,;]+"
    anchors = [a.strip().strip("。；;，,、. ") for a in re.split(sep, raw_a) if a.strip()][:anchor_count]
    if not persona or len(anchors) < 6:
        return ""
    joiner = "、" if lang == "zh" else ", "
    return f"{persona}\n{joiner.join(anchors)}"


def build_messages(system_prompt: str, query: str, inject: str = "system") -> list[dict[str, str]]:
    if not system_prompt:
        return [{"role": "user", "content": query}]
    if inject == "inline":
        wrapped = (
            f"<active_stance>\n{system_prompt}\n</active_stance>\n"
            "(Internal framing only; answer directly without quoting this tag.)\n\n"
            f"{query}"
        )
        return [{"role": "user", "content": wrapped}]
    return [{"role": "system", "content": system_prompt}, {"role": "user", "content": query}]


def run_jungdive(
    query: str,
    model: str,
    base_url: str,
    api_key: str,
    lang: str = "en",
    tier: str = "frontier",
    fast_path: str = "",
    inject: str = "system",
    max_tokens: int = 8192,
    dry_run: bool = False,
) -> dict[str, Any]:
    if fast_path:
        frame = load_fast_path_kernel(fast_path, lang)
        meta: dict[str, Any] = {"gear": "FAST_PATH", "kernel": fast_path, "inject": inject, "system_prompt": frame}
        if dry_run:
            return {**meta, "answer": "[DRY-RUN] Fast-path kernel loaded cleanly."}
        msgs = build_messages(frame, query, inject=inject)
        return {**meta, "answer": chat_completion(base_url, api_key, model, msgs, max_tokens=max_tokens)}

    router_tpl = load_template(ROUTER_FILE, f"step1_router_{lang}")
    dive_tpl = load_template(DIVE_FILE, f"step2b_dive_{lang}")
    router_prompt = router_tpl.format(capacity_tier=tier, conversation=f"[USER]: {query}")

    if dry_run:
        sample_dive = dive_tpl.format(
            primary="distributed systems architecture" if lang == "en" else "分布式系统架构",
            cross="None" if lang == "en" else "无",
            mode="DELIVER",
            anchor_count=10,
            pillar_a_count=5,
            pillar_b_count=5,
        )
        return {
            "gear": "DRY_RUN",
            "inject": inject,
            "router_prompt_chars": len(router_prompt),
            "dive_prompt_chars": len(sample_dive),
            "answer": "[DRY-RUN] Templates loaded and formatted cleanly.",
        }

    # Step 1: Isolated routing call
    raw_route = chat_completion(base_url, api_key, model, [{"role": "user", "content": router_prompt}], max_tokens=4096)
    route = parse_router(raw_route, lang, tier)

    # Step 2: Build compact frame cleanly
    system_prompt = ""
    if route["gear"] == "D1":
        system_prompt = route["persona_cue"]
    elif route["gear"] == "D2":
        dive_prompt = dive_tpl.format(
            primary=route["primary"],
            cross=route["cross"],
            mode=route["mode"],
            anchor_count=10,
            pillar_a_count=5,
            pillar_b_count=5,
        )
        raw_dive = chat_completion(base_url, api_key, model, [{"role": "user", "content": dive_prompt}], max_tokens=6144)
        system_prompt = parse_dive(raw_dive, lang, anchor_count=10)

    # Step 3: Clean frame injection (D0 injects nothing!)
    msgs = build_messages(system_prompt, query, inject=inject)
    answer = chat_completion(base_url, api_key, model, msgs, max_tokens=max_tokens)
    return {**route, "inject": inject, "system_prompt": system_prompt, "answer": answer}


def main() -> None:
    parser = argparse.ArgumentParser(description="JungDive v1.3.1 runnable reference pipeline")
    parser.add_argument("--query", type=str, required=True, help="User prompt to answer")
    parser.add_argument("--model", type=str, default=os.environ.get("JUNGDIVE_MODEL", os.environ.get("OPENAI_MODEL", "gpt-4o")))
    parser.add_argument("--base-url", type=str, default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--api-key", type=str, default=os.environ.get("OPENAI_API_KEY", ""))
    parser.add_argument("--lang", choices=["en", "zh"], default="en")
    parser.add_argument("--tier", choices=["frontier", "compact"], default="frontier")
    parser.add_argument("--fast-path", type=str, default="", help="Optional kernel id from kernels/registry.yaml")
    parser.add_argument("--inject", choices=["system", "inline"], default="system", help="Inject frame via system role or minimal <active_stance> wrapper")
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--dry-run", action="store_true", help="Verify template/kernel loading without making API calls")
    args = parser.parse_args()

    res = run_jungdive(
        query=args.query,
        model=args.model,
        base_url=args.base_url,
        api_key=args.api_key,
        lang=args.lang,
        tier=args.tier,
        fast_path=args.fast_path,
        inject=args.inject,
        max_tokens=args.max_tokens,
        dry_run=args.dry_run,
    )
    meta = {k: v for k, v in res.items() if k != "answer"}
    print(f"[jungdive] {json.dumps(meta, ensure_ascii=False)}", file=sys.stderr)
    print(res["answer"])


if __name__ == "__main__":
    main()
