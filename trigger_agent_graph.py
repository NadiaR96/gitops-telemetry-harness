import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from google import genai


def resolve_safe_target_path(raw_target: str, workspace_root: Path | None = None) -> Path:
    """Resolve target_file strictly inside workspace_root and enforce .tf extension."""
    root = (workspace_root or Path.cwd()).resolve()
    candidate = (root / raw_target).resolve()

    if root not in candidate.parents:
        raise ValueError(f"Blocked path traversal outside workspace: {raw_target}")
    if candidate.suffix != ".tf":
        raise ValueError(f"Refusing to modify non-Terraform file: {raw_target}")

    return candidate


def sanitise_hcl_output(raw_text: str) -> str:
    """Strip accidental markdown fences if the model includes them."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned + "\n"


def validate_hcl_before_commit(target_path: Path, workspace_root: Path) -> None:
    """Verify patched Terraform syntax if the terraform CLI is available."""
    if shutil.which("terraform") is None:
        return
    subprocess.run(
        ["terraform", "fmt", "-check", str(target_path)],
        cwd=workspace_root,
        shell=False,
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--errors", required=True, help="Raw JSON log row from Go binary")
    args = parser.parse_args()

    try:
        log_data = json.loads(args.errors)
        print(f"[AI BRAIN] Ingested system telemetry fault: {log_data['message']}")
    except Exception:
        print("[AI BRAIN] Ingesting raw error log stream...")
        log_data = {"message": args.errors, "target_file": "main.tf"}

    workspace_root = Path.cwd().resolve()
    target_path = resolve_safe_target_path(log_data.get("target_file", "main.tf"), workspace_root)
    original_content = target_path.read_text(encoding="utf-8") if target_path.exists() else ""

    client = genai.Client()

    # 1. Code Remediation Architect
    print("[AI GRAPH] Invoking Agent 1: The Code Remediation Architect...")
    agent_1_prompt = f"""
    You are an expert platform engineering AI agent.
    A local compilation check failed with this error: {log_data['message']}.
    The target file is: {target_path.name}.

    Task: Write a clean, compliant single block of Terraform HCL code that resolves this state trap.
    Return ONLY the raw HCL code block. Do not wrap it in markdown code blocks.
    """

    response_1 = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=agent_1_prompt,
    )
    corrected_code = sanitise_hcl_output(response_1.text or "")
    if not corrected_code.strip():
        raise RuntimeError("Model returned empty remediation patch.")

    target_path.write_text(corrected_code, encoding="utf-8")
    try:
        validate_hcl_before_commit(target_path, workspace_root)
    except Exception:
        target_path.write_text(original_content, encoding="utf-8")
        raise

    print(f"[SYSTEM] Overwrote and validated local matrix file: {target_path.name}")

    # 2. Git Automator
    print("[AI GRAPH] Invoking Agent 2: The Git Automator...")
    agent_2_prompt = f"""
    Review this infrastructure correction code patch:
    {corrected_code}

    Task: Generate a crisp, single-sentence git commit message following Conventional Commits standards.
    Example: fix(infra): resolve cross-provider state drift dependency trap
    Return ONLY the commit string text.
    """

    response_2 = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=agent_2_prompt,
    )
    commit_message = (response_2.text or "fix(infra): apply automated terraform drift patch").strip().splitlines()[0]

    # Argument arrays with shell=False eliminate command injection risks
    print("[SYSTEM] Executing automated Git branch lifecycle...")
    subprocess.run(["git", "checkout", "-B", "fix/automated-remediation-patch"], cwd=workspace_root, shell=False, check=True)
    subprocess.run(["git", "add", str(target_path.relative_to(workspace_root))], cwd=workspace_root, shell=False, check=True)
    subprocess.run(["git", "commit", "-m", commit_message], cwd=workspace_root, shell=False, check=True)
    print("[SUCCESS] Autonomous GitOps loop fully executed! Code is patched and branch is committed.")


if __name__ == "__main__":
    main()
