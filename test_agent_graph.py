from pathlib import Path
import subprocess
import sys
import pytest

from trigger_agent_graph import resolve_safe_target_path, sanitise_hcl_output


def test_agent_gracefully_handles_corrupted_json_stream():
    corrupted_arg = "CRITICAL_SYSTEM_PANIC_CORE_DUMP_ERR"

    result = subprocess.run(
        [sys.executable, "trigger_agent_graph.py", "--errors", corrupted_arg],
        capture_output=True,
        text=True,
        env={"GEMINI_API_KEY": ""},
    )

    assert "[AI BRAIN] Ingesting raw error log stream..." in result.stdout


def test_resolve_safe_target_path_blocks_traversal(tmp_path: Path):
    with pytest.raises(ValueError, match="Blocked path traversal"):
        resolve_safe_target_path("../../etc/passwd", workspace_root=tmp_path)


def test_resolve_safe_target_path_blocks_non_tf_files(tmp_path: Path):
    with pytest.raises(ValueError, match="non-Terraform file"):
        resolve_safe_target_path("server.rb", workspace_root=tmp_path)


def test_resolve_safe_target_path_allows_workspace_tf(tmp_path: Path):
    resolved = resolve_safe_target_path("main.tf", workspace_root=tmp_path)
    assert resolved == (tmp_path / "main.tf").resolve()


def test_sanitise_hcl_output_strips_markdown_fences():
    fenced = '```hcl\nresource "null_resource" "ok" {}\n```'
    assert sanitise_hcl_output(fenced) == 'resource "null_resource" "ok" {}\n'
