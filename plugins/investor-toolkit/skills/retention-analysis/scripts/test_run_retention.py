from pathlib import Path

import run_retention


def test_runner_plan_uses_separate_checkpoint_steps(tmp_path):
    workdir = tmp_path / "run"
    steps = run_retention.build_steps(
        source="source.xlsx",
        output="out.xlsx",
        workdir=str(workdir),
        company="DemoCo",
        lookback=12,
    )

    names = [step["name"] for step in steps]
    assert names == ["survey", "normalize", "compute", "deliver", "recalc", "validate"]
    assert str(workdir / "survey.json") in steps[0]["outputs"]
    assert str(workdir / "customer_revenue_long.csv") in steps[1]["outputs"]
    assert str(workdir / "compute.json") in steps[2]["outputs"]
    assert steps[5]["needs_recalc_flag"] is True
    assert steps[3]["cmd"][:4] == [
        run_retention.sys.executable,
        str(Path(run_retention.HERE) / "deliver.py"),
        str(workdir / "customer_revenue_long.csv"),
        "out.xlsx",
    ]
    assert "--compute-json" in steps[3]["cmd"]


def test_recalc_converts_in_temp_dir_then_replaces_workbook(tmp_path, monkeypatch):
    workbook = tmp_path / "out.xlsx"
    workbook.write_text("original", encoding="utf-8")
    calls = []

    monkeypatch.setattr(run_retention.shutil, "which", lambda name: "/usr/bin/soffice")

    def fake_run(cmd, check):
        calls.append(cmd)
        outdir = Path(cmd[cmd.index("--outdir") + 1])
        source = Path(cmd[-1])
        assert outdir != workbook.parent
        assert source.parent != workbook.parent
        (outdir / source.name).write_text("recalculated", encoding="utf-8")

    monkeypatch.setattr(run_retention.subprocess, "run", fake_run)

    assert run_retention.run_recalc(str(workbook)) is True
    assert workbook.read_text(encoding="utf-8") == "recalculated"
    assert calls
