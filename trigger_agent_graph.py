import os
import sys
import json
import argparse
from google import genai
from google.genai import types

def main():
    # 1. Parse the structural Go JSON log payload from the shell arguments
    parser = argparse.ArgumentParser()
    parser.add_argument('--errors', required=True, help='Raw JSON log row from Go binary')
    args = parser.parse_args()

    try:
        log_data = json.loads(args.errors)
        print(f"[AI BRAIN] Ingested system telemetry fault: {log_data['message']}")
    except Exception:
        print("[AI BRAIN] Ingesting raw error log stream...")
        log_data = {"message": args.errors, "target_file": "main.tf"}

    # Initialize the cutting-edge Google GenAI client
    # (Expects your GEMINI_API_KEY environment variable to be loaded)
    client = genai.Client()

    # 2. DEFINE AGENT 1: The Code Remediation Architect
    print("[AI GRAPH] Invoking Agent 1: The Code Remediation Architect...")
    agent_1_prompt = f"""
    You are an expert platform engineering AI agent. 
    A local compilation check failed with this error: {log_data['message']}.
    The target file is: {log_data['target_file']}.
    
    Task: Write a clean, compliant single block of Terraform HCL code that resolves this state trap.
    Return ONLY the raw HCL code block. Do not wrap it in markdown code blocks.
    """
    
    response_1 = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=agent_1_prompt,
    )
    corrected_code = response_1.text.strip()
    print("[AI GRAPH] Agent 1 successfully compiled infrastructure remediation patch.")

    # Native action: Write the AI's fix directly to disk
    with open(log_data['target_file'], 'w') as f:
        f.write(corrected_code)
    print(f"[SYSTEM] Overwrote local matrix file: {log_data['target_file']}")

    # 3. DEFINE AGENT 2: The Git Automator
    print("[AI GRAPH] Invoking Agent 2: The Git Automator...")
    agent_2_prompt = f"""
    Review this infrastructure correction code patch:
    {corrected_code}
    
    Task: Generate a crisp, single-sentence git commit message following Conventional Commits standards.
    Example: fix(infra): resolve cross-provider state drift dependency trap
    Return ONLY the commit string text.
    """
    
    response_2 = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=agent_2_prompt,
    )
    commit_message = response_2.text.strip()
    print(f"[AI GRAPH] Agent 2 generated commit tracking hash: '{commit_message}'")

    # Native System Execution: Drop down into the shell to automate Git tracking
    print("[SYSTEM] Executing automated Git branch lifecycle...")
    os.system("git checkout -b fix/automated-remediation-patch")
    os.system(f"git add {log_data['target_file']}")
    os.system(f"git commit -m '{commit_message}'")
    print("[SUCCESS] Autonomous GitOps loop fully executed! Code is patched and branch is committed.")

if __name__ == "__main__":
    main()
