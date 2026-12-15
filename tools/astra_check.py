"""Compact read-only CyberSprite preflight. Run with the project Python."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def read(project, command):
    run = subprocess.run(
        [str(Path(sys.executable).with_name("csp")), "-p", project,
         "--format", "json", command],
        capture_output=True, text=True, timeout=90, check=False,
    )
    if run.returncode:
        raise ValueError(f"{command} failed ({run.returncode}), run csp directly")
    data = json.loads(run.stdout)
    if data["ok"] is not True:
        raise ValueError(f"{command} failed")
    return data


def check(project):
    info = read(project, "info")
    validation = read(project, "validate")
    report = validation["result"]
    summary = info["result"]["summary"]
    rev = info["revision"]
    if rev is None or any(value != rev for value in (
        summary["revision"], validation["revision"], report["revision"]
    )):
        raise ValueError("revision changed, retry")
    width, height = summary["width"], summary["height"]
    aligned = width % 8 == height % 8 == 0
    tiles = (width // 8) * (height // 8) if aligned else None
    return {
        "validation_ok": report["ok"] is True and report["counts"]["error"] == 0,
        "revision": rev, "size": [width, height], "frames": summary["frames"],
        "platform": summary["platform"], "palette_entries": summary["palette_size"],
        "counts": report["counts"],
        "cli_warnings": sum(len(x["warnings"]) for x in (info, validation)),
        "rules": sorted({issue["rule"] for issue in report["issues"]}),
        "aligned_8x8": aligned,
        "raw_bytes_per_full_plane": None if tiles is None else {
            "2bpp": tiles * 16, "4bpp": tiles * 32,
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    args = parser.parse_args()
    try:
        result = check(args.project)
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"validation_ok": False, "error": str(exc)[:240]}))
        sys.exit(2)
    print(json.dumps(result, separators=(",", ":")))
    sys.exit(0 if result["validation_ok"] else 1)
