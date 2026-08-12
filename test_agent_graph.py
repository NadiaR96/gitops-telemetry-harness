import subprocess
import sys

def test_agent_gracefully_handles_corrupted_json_stream():
    # 1. Mock a completely corrupted, non-JSON error stream string argument
    corrupted_arg = "CRITICAL_SYSTEM_PANIC_CORE_DUMP_ERR"
    
    # 2. Invoke your real Python script as a local system subprocess subprocess
    # We pass an empty environment matrix to force the Gemini client initialization to fail early,
    # letting us test your string extraction logic without triggering live model costs.
    result = subprocess.run(
        [sys.executable, "trigger_agent_graph.py", "--errors", corrupted_arg],
        capture_output=True,
        text=True,
        env={"GEMINI_API_KEY": ""} # Explicitly strip key tokens to prevent cloud execution
    )
    
    # 3. Assert that your fallback exception catch statement triggered successfully
    assert "[AI BRAIN] Ingesting raw error log stream..." in result.stdout
