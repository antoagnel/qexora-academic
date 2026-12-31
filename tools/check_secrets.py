"""Check tracked working files without printing or verifying credential values."""
import json
from pathlib import Path
import subprocess
import sys


def forbidden(path):
    name = Path(path).name.lower()
    return (name == ".env" or (name.startswith(".env.") and name != ".env.example")
            or name.endswith((".key", ".pem")))


def main():
    root = Path(__file__).resolve().parents[1]
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    blocked = [p for p in paths.decode(errors="replace").split("\0") if forbidden(p)]
    if blocked:
        for path in blocked:
            print(f"Remove private configuration or key file from Git: {path!r}")
        return 1
    scan = subprocess.check_output(
        [sys.executable, "-m", "detect_secrets", "scan", "--no-verify"], cwd=root
    )
    findings = json.loads(scan)["results"]
    for path, matches in findings.items():
        for match in matches:
            print(f"Review {path!r} line {match['line_number']} for a possible secret.")
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
