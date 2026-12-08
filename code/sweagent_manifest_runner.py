import json
import os
import sys
import time
import traceback
from pathlib import Path

import litellm
import yaml

os.chdir("/opt/sweagent-src")

from sweagent.run.run_single import RunSingle, RunSingleConfig

ROOT = Path("/tmp/p6d0")
INSTANCE = sys.argv[1] if len(sys.argv) > 1 else "astropy__astropy-13033"
MODE = sys.argv[2] if len(sys.argv) > 2 else "plain"
MAX_STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 5
IDIR = ROOT / "instances" / INSTANCE
OUT = ROOT / "manifest_runs" / INSTANCE / MODE
OUT.mkdir(parents=True, exist_ok=True)

litellm.model_cost["openai/qwen3-coder"] = {
    "max_tokens": 32768, "max_input_tokens": 32768, "max_output_tokens": 8192,
    "input_cost_per_token": 0.0, "output_cost_per_token": 0.0,
    "litellm_provider": "openai", "mode": "chat",
    "supports_function_calling": True, "supports_vision": False,
}
litellm.model_cost["openai/qwen2.5-coder-32b-awq"] = dict(litellm.model_cost["openai/qwen3-coder"])
litellm.model_cost["openai/qwen3.5-35b-a3b"] = dict(litellm.model_cost["openai/qwen3-coder"])
litellm.model_cost["openai/deepseek-v4-pro"] = {
    "max_tokens": 393216,
    "max_input_tokens": 1048576,
    "max_output_tokens": 393216,
    "input_cost_per_token": 0.0,
    "output_cost_per_token": 0.0,
    "litellm_provider": "openai",
    "mode": "chat",
    "supports_function_calling": True,
    "supports_vision": False,
}
litellm.model_cost["openai/deepseek-flash"] = dict(litellm.model_cost["openai/deepseek-v4-pro"])
litellm.model_cost["openai/glm-4.6"] = {
    "max_tokens": 131072,
    "max_input_tokens": 131072,
    "max_output_tokens": 32768,
    "input_cost_per_token": 0.0,
    "output_cost_per_token": 0.0,
    "litellm_provider": "openai",
    "mode": "chat",
    "supports_function_calling": True,
    "supports_vision": False,
}
litellm.model_cost["openai/kimi-k3.1-pro"] = {
    "max_tokens": 262144,
    "max_input_tokens": 262144,
    "max_output_tokens": 32768,
    "input_cost_per_token": 0.0,
    "output_cost_per_token": 0.0,
    "litellm_provider": "openai",
    "mode": "chat",
    "supports_function_calling": True,
    "supports_vision": False,
}
litellm.model_cost["openai/kimi-k3"] = dict(litellm.model_cost["openai/kimi-k3.1-pro"])

base = yaml.safe_load(open("/opt/sweagent-src/config/default.yaml", encoding="utf-8"))
rc = json.load(open(IDIR / "replay_config.json", encoding="utf-8"))
meta = json.load(open(IDIR / "meta.json", encoding="utf-8"))
key = json.load(open(ROOT / "model_api.json", encoding="utf-8-sig"))
test_patch = (IDIR / "test.patch").read_text(encoding="utf-8")
failed_patch = (IDIR / "failed.patch").read_text(encoding="utf-8")

cfg_dict = base
cfg_dict["agent"]["type"] = "default"
model_name = key.get("model", "openai/qwen2.5-coder-32b-awq")
cfg_dict["agent"]["model"] = {
    "name": model_name,
    "api_base": key["base_url"],
    "api_key": key["api_key"],
    "temperature": 1.0 if "kimi" in model_name.lower() else 0.8,
    "per_instance_cost_limit": 0.0,
    "total_cost_limit": 0.0,
}
cfg_dict["agent"]["history_processors"] = base["agent"].get("history_processors", [])
if MODE == "toolswitch":
    cfg_dict["agent"]["tools"]["bundles"] = [
        {"path": "tools/registry"},
        {"path": "tools/defaults"},
        {"path": "tools/search"},
        {"path": "tools/edit_anthropic"},
        {"path": "tools/submit"},
    ]
elif MODE == "toolswitch2":
    cfg_dict["agent"]["tools"]["bundles"] = [
        {"path": "tools/registry"},
        {"path": "tools/defaults"},
        {"path": "tools/search"},
        {"path": "tools/edit_rewrite"},
        {"path": "tools/submit"},
    ]
if MODE == "plain" or MODE.startswith("glm"):
    cfg_dict["agent"]["tools"]["parse_function"] = {"type": "action_only"}
cfg_dict["env"] = rc["env"]
cfg_dict["env"]["deployment"]["docker_args"] = ["--memory=6g"]
cfg_dict["env"]["deployment"]["python_standalone_dir"] = None
cfg_dict["problem_statement"] = rc["problem_statement"]
cfg_dict["actions"] = rc["actions"]
cfg_dict["output_dir"] = str(OUT)
cfg_dict["env_var_path"] = None

cfg = RunSingleConfig.model_validate(cfg_dict)
run = RunSingle.from_config(cfg)
env = run.env
agent = run.agent
outdir = OUT / run.problem_statement.id
outdir.mkdir(parents=True, exist_ok=True)


def filter_test_paths(diff: str) -> str:
    if not diff.strip():
        return ""
    paths = []
    for line in test_patch.splitlines():
        if line.startswith("+++ b/"):
            paths.append(line[6:].strip())
    if not paths:
        return diff
    out, keep = [], True
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            keep = not any(("/" + p) in line for p in paths)
        if keep:
            out.append(line)
    result = "\n".join(out) + "\n"
    return result if result.strip() else ""


records = []
try:
    env.start()
    agent.setup(env=env, problem_statement=run.problem_statement, output_dir=outdir)
    print(f"[{INSTANCE}/{MODE}] setup done; history {len(agent.history)}")
    env.write_file("/tmp/test_patch.diff", test_patch)
    env.write_file("/tmp/failed.patch", failed_patch)
    apply_cmd = "cd /testbed && git apply /tmp/test_patch.diff && echo APPLIED"
    if MODE not in ("rollback", "glm_rollback", "zhipu_rollback"):
        apply_cmd = "cd /testbed && git apply /tmp/test_patch.diff && git apply /tmp/failed.patch && echo APPLIED"
    print("[apply]", env.communicate(apply_cmd, timeout=120)[-200:])

    hist = json.load(open(IDIR / "history.json", encoding="utf-8"))
    if MODE in ("rewrite", "rollback", "glm_rewrite", "glm_rollback", "zhipu_rewrite", "zhipu_rollback"):
        print(f"[{INSTANCE}/{MODE}] keep setup history {len(agent.history)}")
    else:
        if MODE == "plain" or MODE.startswith("glm"):
            clean = []
            for m in hist:
                item = dict(m)
                item.pop("tool_calls", None)
                item.pop("tool_call_ids", None)
                if item.get("role") == "tool":
                    item["role"] = "user"
                    item["content"] = "[tool observation]\n" + (item.get("content") or "")
                item["message_type"] = "user" if item.get("role") == "user" else item.get("message_type", "user")
                clean.append(item)
            agent.history = clean
        else:
            agent.history = hist
    if MODE in ("none", "glm_none", "zhipu_none", "kimi_none"):
        prompt = "Continue."
    elif MODE in ("rewrite", "glm_rewrite", "zhipu_rewrite"):
        prompt = ("A previous attempt failed on this task. The current /testbed still fails the target "
                  "tests. First `open` the relevant source file, inspect it, and edit it to make the "
                  "target tests pass. Do NOT submit until you believe it is fixed.")
    elif MODE in ("retry", "glm_retry", "zhipu_retry", "kimi_retry", "toolswitch", "toolswitch2"):
        prompt = ("Your previous attempt failed: the target tests still fail. Continue from the current "
                  "/testbed state. Use the available tools to inspect the code and `edit` the source so "
                  "the tests pass. Do not just resubmit the same patch; do NOT submit until you believe "
                  "the tests pass.")
    elif MODE in ("rollback", "glm_rollback", "zhipu_rollback"):
        prompt = ("The previous failed patch has been rolled back: /testbed is at the base commit and "
                  "the target tests still fail. Inspect the relevant source file, edit it, and make the "
                  "target tests pass. Do NOT submit until you believe it is fixed.")
    else:
        prompt = ("You are a bash agent. Reply with exactly ONE bash command from the available commands, "
                  "with no explanation, no JSON, no markdown fences, and no tool calls. "
                  "The target tests currently fail. Start by running: open <relevant source file>\n"
                  "Inspect the code, then use `edit` to fix it. The edit syntax is:\n"
                  "edit <exact old text>\n<replacement text>\nend_of_edit\n"
                  "Do NOT run `submit` until you believe the tests pass.")
    agent._append_history({"role": "user", "content": prompt,
                           "agent": agent.name, "message_type": "user"})

    prev = agent.model.stats.model_dump()
    for i in range(1, MAX_STEPS + 1):
        t0 = time.time()
        step = agent.step()
        dt = int((time.time() - t0) * 1000)
        cur = agent.model.stats.model_dump()
        rec = {
            "instance": INSTANCE, "mode": MODE, "step": i,
            "latency_ms": dt,
            "api_calls": cur["api_calls"] - prev["api_calls"],
            "tokens_sent": cur["tokens_sent"] - prev["tokens_sent"],
            "tokens_received": cur["tokens_received"] - prev["tokens_received"],
            "action": step.action, "done": step.done,
            "exit_status": step.exit_status,
            "observation": str(step.observation)[:2000],
        }
        records.append(rec)
        print(f"[{INSTANCE}/{MODE} step {i}] calls={rec['api_calls']} "
              f"tok={rec['tokens_sent']}/{rec['tokens_received']} done={step.done} "
              f"action={str(step.action)[:120]!r}")
        prev = cur
        agent.save_trajectory()
        if step.done:
            if MODE in ("none", "glm_none", "zhipu_none", "kimi_none") or i == MAX_STEPS:
                break
            agent._append_history({
                "role": "user",
                "content": "Submission received, but keep working: if you are not sure the fix is correct, "
                           "continue inspecting/editing. Do not submit again until you believe the tests pass.",
                "agent": agent.name, "message_type": "user",
            })
            print(f"[{INSTANCE}/{MODE} step {i}] submit -> continue")

    try:
        full = env.communicate("cd /testbed && timeout 20 git --no-pager diff HEAD -- .", timeout=30)
        patch = filter_test_paths(full)
    except Exception as exc:
        print("[patch] capture failed", repr(exc))
        patch = ""
    (OUT / "model.patch").write_text(patch, encoding="utf-8")
    pred = {"instance_id": INSTANCE, "model_name_or_path": f"{MODE}-{INSTANCE}", "model_patch": patch}
    (OUT / "pred.jsonl").write_text(json.dumps(pred) + "\n", encoding="utf-8")
    print("[patch]", len(patch), "->", OUT / "pred.jsonl")
finally:
    (OUT / "steps.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")
    try:
        env.close()
    except Exception:
        pass
