import json
import os
import stat
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
MERGE_SCRIPT = REPO_ROOT / "opencode" / "merge-configs"


def _write_fragment(fragments_dir: Path, name: str, content) -> Path:
    path = fragments_dir / f"{name}.jsonc"
    if isinstance(content, str):
        path.write_text(content, encoding="utf-8")
    else:
        path.write_text(json.dumps(content), encoding="utf-8")
    return path


class MergeHarness:
    def __init__(self, root: Path):
        self.root = root
        self.script = root / "opencode" / "merge-configs"
        self.fragments_dir = root / "opencode" / "fragments"
        self.build_dir = root / "opencode" / "build"
        self.output_file = self.build_dir / "opencode.jsonc"
        self.fragments_dir.mkdir(parents=True, exist_ok=True)
        self.build_dir.mkdir(parents=True, exist_ok=True)

    def write_fragment(self, name: str, content) -> Path:
        return _write_fragment(self.fragments_dir, name, content)

    def run(self, *names: str, env=None, check=True):
        cmd = [str(self.script), *names]
        proc = subprocess.run(
            cmd,
            cwd=self.root,
            text=True,
            capture_output=True,
            env=env or os.environ.copy(),
        )
        if check and proc.returncode != 0:
            raise AssertionError(
                f"merge-configs failed (exit {proc.returncode})\n"
                f"cmd: {cmd}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
            )
        return proc

    def merge(self, *names: str) -> dict:
        self.run(*names, check=True)
        assert self.output_file.exists(), f"expected output at {self.output_file}"
        return json.loads(self.output_file.read_text(encoding="utf-8"))

    def merge_text(self, *names: str) -> str:
        self.run(*names, check=True)
        return self.output_file.read_text(encoding="utf-8")


@pytest.fixture
def harness(tmp_path: Path) -> MergeHarness:
    """Isolated copy of merge-configs with an empty fragments dir."""
    root = tmp_path / "repo"
    (root / "opencode").mkdir(parents=True)
    # Copy the real merge script so tests exercise the actual implementation.
    script_dst = root / "opencode" / "merge-configs"
    script_dst.write_text(MERGE_SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    script_dst.chmod(script_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return MergeHarness(root)


@pytest.fixture
def real_repo_harness(tmp_path: Path) -> MergeHarness:
    """Harness preloaded with the real repo fragments."""
    root = tmp_path / "repo"
    (root / "opencode").mkdir(parents=True)
    script_dst = root / "opencode" / "merge-configs"
    script_dst.write_text(MERGE_SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    script_dst.chmod(script_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    h = MergeHarness(root)
    real_fragments = REPO_ROOT / "opencode" / "fragments"
    for frag in real_fragments.glob("*.jsonc"):
        (h.fragments_dir / frag.name).write_text(frag.read_text(encoding="utf-8"), encoding="utf-8")
    return h
