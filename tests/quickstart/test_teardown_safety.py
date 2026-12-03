"""Verify participant teardown guards without running azd down or contacting Azure."""

from __future__ import annotations

import json
import os
import shutil
import subprocess

import pytest
import yaml

from conftest import REPO_ROOT

CONFIGURATIONS = (
    "azure.yaml",
    "labs/06-deploy-with-azd/start/azure.yaml",
    "labs/06-deploy-with-azd/solution/azure.yaml",
)


def load_guard(configuration):
    data = yaml.safe_load((REPO_ROOT / configuration).read_text(encoding="utf-8"))
    return data["hooks"]["predown"]


@pytest.mark.parametrize("configuration", CONFIGURATIONS)
@pytest.mark.parametrize("resource_group", ("rg-allclear-p07", ""))
def test_predown_blocks_before_teardown(configuration, resource_group, tmp_path):
    guard = load_guard(configuration)
    assert guard.get("continueOnError", False) is False
    shell = shutil.which(guard["shell"])
    assert shell, f"Missing test shell: {guard['shell']}"
    marker = tmp_path / "teardown-attempted"
    result = subprocess.run(
        [shell, "-c", guard["run"] + "\nprintf teardown > teardown-attempted\n"],
        cwd=tmp_path,
        env={**os.environ, "AZURE_RESOURCE_GROUP": resource_group},
        text=True,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert result.returncode != 0
    assert "blocked" in result.stderr.lower()
    assert "resource group" in result.stderr.lower()
    assert not marker.exists()


@pytest.mark.parametrize("configuration", CONFIGURATIONS)
def test_azd_hook_runner_propagates_guard_failure(configuration, tmp_path):
    azd = shutil.which("azd")
    if azd is None:
        pytest.skip("azd is not installed; direct hook tests still run")
    data = yaml.safe_load((REPO_ROOT / configuration).read_text(encoding="utf-8"))
    if configuration == "labs/06-deploy-with-azd/start/azure.yaml":
        # Complete the exercise's empty service only in the temporary fixture.
        data["services"]["backend"] = {
            "project": "./backend",
            "language": "python",
            "host": "containerapp",
        }
    (tmp_path / "azure.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    environment = tmp_path / ".azure" / "safety"
    environment.mkdir(parents=True)
    (environment / ".env").write_text('AZURE_ENV_NAME="safety"\n', encoding="utf-8")
    (tmp_path / ".azure" / "config.json").write_text(
        json.dumps({"version": 1, "defaultEnvironment": "safety"}),
        encoding="utf-8",
    )
    result = subprocess.run(
        [azd, "hooks", "run", "predown", "--environment", "safety", "--no-prompt"],
        cwd=tmp_path,
        env={
            **os.environ,
            "AZURE_CONFIG_DIR": str(tmp_path / "azure-cli"),
            "AZURE_DEV_COLLECT_TELEMETRY": "no",
        },
        text=True,
        capture_output=True,
        check=False,
        timeout=30,
    )
    assert result.returncode != 0
    assert "blocked" in (result.stdout + result.stderr).lower()
