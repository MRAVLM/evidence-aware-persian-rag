"""Run a command, retain exact stdout/stderr/exit code in create-only log files.

python -m revised.src.capture_measurement_command --log-prefix PATH -- python ...
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log-prefix", type=Path, required=True)
    parser.add_argument("argv", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
    if not argv:
        parser.error("No command supplied")
    prefix = args.log_prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    paths = [Path(str(prefix) + suffix) for suffix in (".stdout.txt", ".stderr.txt", ".command.json")]
    if any(p.exists() for p in paths):
        raise FileExistsError("A raw command log already exists; select another prefix")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    process = subprocess.run(argv, capture_output=True, env=env)
    for path, content in zip(paths[:2], (process.stdout, process.stderr)):
        with path.open("xb") as stream:
            stream.write(content)
    with paths[2].open("x", encoding="utf-8") as stream:
        json.dump({"argv": argv, "cwd": str(Path.cwd()), "exit_code": process.returncode}, stream, indent=2)
        stream.write("\n")
    sys.stdout.buffer.write(process.stdout)
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(process.stderr)
    sys.stderr.buffer.flush()
    print(json.dumps({"exit_code": process.returncode, "stdout_file": str(paths[0]),
                      "stderr_file": str(paths[1]), "command_file": str(paths[2])}))
    return process.returncode


if __name__ == "__main__":
    sys.exit(main())
