"""Tests for ch01_classic_fewshot_persona_regex."""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).parent


def _load(filename: str):
    import sys
    mod_name = f"{HERE.name}_{filename.replace(".py", "")}"
    spec = importlib.util.spec_from_file_location(mod_name, HERE / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_beginner_returns_valid_extraction():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert res["few_shot_len"] > res["zero_shot_len"]
    assert res["few_shot_has_examples"] is True
    assert res["extracted_count"] == 3


def test_expert_resilient_beats_strict_regex():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["cases_count"] == 16
    assert res["resilient_field_recall"] > res["strict_field_recall"]
    assert res["recall_gain"] > 0.1
    assert res["strict_failure_tags"]
    assert Path(res["output_path"]).name == "ch01_regex_eval.json"
    assert Path(res["output_path"]).exists()
