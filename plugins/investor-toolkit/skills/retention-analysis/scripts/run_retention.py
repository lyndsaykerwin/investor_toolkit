#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent


def build_steps(source: str, output: str, workdir: str, company: str = "", lookback: int = 12) -> list[dict]:
    wd = Path(workdir)
    survey_json = wd / "survey.json"
    config_json = wd / "survey-config.json"
    long_csv = wd / "customer_revenue_long.csv"
    normalize_report = wd / "normalize-report.json"
    compute_json = wd / "compute.json"
    receipt_json = wd / "validation_receipt.json"
    deliver_cmd = [
        sys.executable,
        str(HERE / "deliver.py"),
        str(long_csv),
        output,
        "--compute-json",
        str(compute_json),
        "--config",
        str(config_json),
        "--company",
        company,
        "--lookback",
        str(lookback),
    ]
    if Path(source).suffix.lower() not in {".csv", ".txt"}:
        deliver_cmd.extend(["--source", source])

    return [
        {
            "name": "survey",
            "cmd": [sys.executable, str(HERE / "survey.py"), source, "--json", "--emit-config", str(config_json)],
            "outputs": [str(survey_json), str(config_json)],
            "capture_stdout": str(survey_json),
        },
        {
            "name": "normalize",
            "cmd": [
                sys.executable,
                str(HERE / "source_normalize.py"),
                "--source",
                source,
                "--out",
                str(long_csv),
                "--report-json",
                str(normalize_report),
                "--config",
                str(config_json),
            ],
            "outputs": [str(long_csv), str(normalize_report)],
        },
        {
            "name": "compute",
            "cmd": [
                sys.executable,
                str(HERE / "compute.py"),
                str(long_csv),
                "--lookback",
                str(lookback),
                "--output",
                str(compute_json),
            ],
            "outputs": [str(compute_json)],
        },
        {
            "name": "deliver",
            "cmd": deliver_cmd,
            "outputs": [output],
        },
        {"name": "recalc", "cmd": ["__PYTHON__", "recalc"], "outputs": [output]},
        {
            "name": "validate",
            "cmd": [
                sys.executable,
                str(HERE / "validate_workbook.py"),
                "--workbook",
                output,
                "--source-file",
                source,
                "--compute-json",
                str(compute_json),
                "--receipt",
                str(receipt_json),
                "--lookback",
                str(lookback),
            ],
            "outputs": [str(receipt_json)],
            "needs_recalc_flag": True,
        },
    ]


def run_step(step: dict, state: dict | None = None) -> None:
    if step["cmd"] == ["__PYTHON__", "recalc"]:
        recalc_ok = run_recalc(step["outputs"][0])
        if state is not None:
            state["libreoffice_recalculated"] = recalc_ok
        return
    cmd = list(step["cmd"])
    if step.get("needs_recalc_flag") and state and state.get("libreoffice_recalculated"):
        cmd.append("--libreoffice-recalculated")
    stdout_path = step.get("capture_stdout")
    if stdout_path:
        Path(stdout_path).parent.mkdir(parents=True, exist_ok=True)
        with open(stdout_path, "w", encoding="utf-8") as fh:
            subprocess.run(cmd, check=True, stdout=fh)
    else:
        subprocess.run(cmd, check=True)


def run_recalc(workbook_path: str) -> bool:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    mac_soffice = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if not soffice and os.path.exists(mac_soffice):
        soffice = mac_soffice
    if not soffice:
        print("[run_retention] LibreOffice not found; validation will report recalc=false", file=sys.stderr)
        return False
    workbook = Path(workbook_path).resolve()
    with tempfile.TemporaryDirectory(prefix="retention-recalc-") as tmp:
        tmpdir = Path(tmp)
        source = tmpdir / workbook.name
        shutil.copy2(workbook, source)
        subprocess.run(
            [
                soffice,
                "--headless",
                "--convert-to",
                "xlsx",
                "--outdir",
                str(tmpdir),
                str(source),
            ],
            check=True,
        )
        shutil.copy2(tmpdir / workbook.name, workbook)
    return True


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run retention analysis from source workbook/CSV through validation.")
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workdir", default=None)
    parser.add_argument("--company", default="")
    parser.add_argument("--lookback", type=int, default=12)
    parser.add_argument("--from-step", choices=["survey", "normalize", "compute", "deliver", "recalc", "validate"], default=None)
    args = parser.parse_args(argv)

    workdir = args.workdir or str(Path(args.out).with_suffix("")) + "_work"
    Path(workdir).mkdir(parents=True, exist_ok=True)
    steps = build_steps(args.source, args.out, workdir, args.company, args.lookback)
    active = args.from_step is None
    state = {"libreoffice_recalculated": False}
    for step in steps:
        if step["name"] == args.from_step:
            active = True
        if not active:
            continue
        print(f"[run_retention] {step['name']}")
        run_step(step, state)
    print(
        json.dumps(
            {
                "source_file": str(Path(args.source).resolve()),
                "source_file_status": "processed",
                "output_files": [str(Path(args.out).resolve())],
                "workdir": str(Path(workdir).resolve()),
                "blocked_metrics": [],
                "follow_up_requests": [],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
