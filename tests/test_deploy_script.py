import os
import stat
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "deploy/aws/deploy.sh"


@pytest.fixture
def server(tmp_path):
    """The real deploy script, pointed at a temporary folder with stand-ins for the server's commands."""
    log = tmp_path / "calls.log"
    app_dir, bin_dir = tmp_path / "app", tmp_path / "bin"
    (app_dir / ".venv/bin").mkdir(parents=True)
    bin_dir.mkdir()
    env_file = tmp_path / "migrate.env"
    env_file.write_text("DATABASE_URL=test\n")

    def stub(path, extra=""):
        path.write_text(f'#!/bin/bash\necho "{path.name} $*" >> "{log}"\n{extra}\n')
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    for name in ("git", "uv", "sudo"):
        stub(bin_dir / name)
    stub(bin_dir / "curl", 'case "$*" in *http_code*) printf 200;; esac')
    # An older commit has no file for the newest migration, so Alembic stops there.
    stub(app_dir / ".venv/bin/alembic", '[ -z "$OLD_COMMIT" ] || exit 1')
    script = tmp_path / "deploy.sh"
    script.write_text(SCRIPT.read_text().replace("/opt/career-platform", str(app_dir))
                      .replace("/etc/career-platform/migrate.env", str(env_file)))

    def run(*args, **env):
        result = subprocess.run(["bash", str(script), *args], capture_output=True, text=True,
                                env={**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", **env})
        return result, log.read_text()

    return run


def test_deploy_migrates_then_restarts(server):
    result, calls = server()
    assert result.returncode == 0, result.stderr
    assert calls.index("alembic upgrade head") < calls.index("sudo systemctl restart")


def test_rollback_to_an_older_commit_skips_migrations_and_restarts(server):
    result, calls = server("abc123", OLD_COMMIT="1", SKIP_MIGRATIONS="1")
    assert result.returncode == 0, result.stderr
    assert "git checkout --detach abc123" in calls
    assert "alembic" not in calls
    assert "sudo systemctl restart career-platform" in calls
