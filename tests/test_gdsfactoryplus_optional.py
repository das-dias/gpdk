"""gdsfactoryplus is an opt-in extra: a plain install never pulls it."""

import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())


def _names(reqs):
    return [r for r in reqs if r.startswith(("gdsfactoryplus", "gsim"))]


def test_pyproject_shape():
    """The extra exists, nothing else carries gdsfactoryplus, dev self-references it."""
    project = PYPROJECT["project"]
    extras = project["optional-dependencies"]
    assert extras["gdsfactoryplus"] == ["gdsfactoryplus"]
    assert not _names(project["dependencies"])
    for name, reqs in extras.items():
        if name != "gdsfactoryplus":
            assert not _names(reqs), name
    assert "gpdk[gdsfactoryplus]" in PYPROJECT["dependency-groups"]["dev"]


def test_other_extras_exclude_gdsfactoryplus():
    """Every other extra resolves without gdsfactoryplus or gsim."""
    out = subprocess.run(
        [
            "uv",
            "export",
            "--no-dev",
            "--all-extras",
            "--no-extra",
            "gdsfactoryplus",
            "--no-hashes",
            "--no-emit-project",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    bad = [
        line for line in out.splitlines() if line.startswith(("gdsfactoryplus", "gsim"))
    ]
    assert not bad, bad


def test_import_does_not_load_gdsfactoryplus():
    """Importing gpdk never loads gdsfactoryplus."""
    code = "import sys, gpdk; assert 'gdsfactoryplus' not in sys.modules"
    subprocess.run([sys.executable, "-c", code], check=True)
