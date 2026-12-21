import os
import subprocess

import pytest

from snakemake_executor_plugin_googlebatch.command import COSWriter


@pytest.mark.parametrize("job_status", [0, 17])
def test_entrypoint_reports_job_status(tmp_path, job_status):
    # Fake pip so the generated container entrypoint can run offline.
    python = tmp_path / "python3"
    python.write_text("#!/bin/sh\nexit 0\n")
    python.chmod(0o755)
    env = dict(os.environ, PATH=f"{tmp_path}:{os.environ['PATH']}")
    writer = COSWriter(command=f"bash -c 'exit {job_status}'")
    setup = writer.setup().replace("/tmp/workdir", str(tmp_path))
    subprocess.run(["bash", "-c", setup], check=True, env=env)
    result = subprocess.run(["bash", str(tmp_path / "entrypoint.sh")], env=env)
    assert result.returncode == job_status
