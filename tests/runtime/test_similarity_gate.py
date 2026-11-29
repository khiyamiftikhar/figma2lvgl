"""v0.8.0 visual gate (design doc 13 rev 2, section 5; plan rev 3).

tests/runtime/similarity_gate.json holds, per frame, its similarity to
Figma's own 1x PNG measured before any styling code (the baseline), the
threshold a targeted frame must reach by the release, and the frames
allowed to drop, each with its reason.

- Always: no frame's similarity goes below its baseline, except the named
  exceptions (rendering is deterministic, so the only slack is rounding).
  A frame whose drop was investigated and found unrelated to styling has
  a "floor" (the measured value) with the investigation as its reason; it
  must not go below that.
- With "enforce_thresholds" true (set by the release PR): every targeted
  frame reaches its threshold.

Similarity is a pixel count, not a judgement: every changed L10 reference
is also reviewed next to Figma's PNG (doc 13, section 5).
"""

import json
from pathlib import Path

import pytest

from tests.golden_cases import CASES
from tests.runtime.harness import keep_artifacts, run_case
from tests.runtime.showcase import FIGMA_PNGS, metrics

GATE = json.loads((Path(__file__).with_name("similarity_gate.json")).read_text(encoding="utf-8"))
ROUNDING = 0.00005     # the baseline is stored to four decimals


@pytest.mark.parametrize("case", sorted({k.split("/")[0] for k in GATE["frames"]}))
def test_similarity_gate(case, lvgl, tmp_path):
    result = run_case(case, lvgl, tmp_path, mode="render")
    if result.returncode != 0 or not result.done:
        keep_artifacts(tmp_path, case)
    assert result.returncode == 0 and result.done, result.describe()
    seen, problems = set(), []
    for screen, _gen, _layers, sim in metrics(result, CASES[case][0], FIGMA_PNGS[case]):
        key = f"{case}/{screen}"
        entry = GATE["frames"].get(key)
        if entry is None:
            problems.append(f"{key}: no baseline in similarity_gate.json")
            continue
        seen.add(key)
        lowest = entry.get("floor", entry["baseline"])
        if sim < lowest - ROUNDING and "exception" not in entry:
            problems.append(f"{key}: similarity {sim:.4f} is below its "
                            f"{'floor' if 'floor' in entry else 'baseline'} {lowest:.4f}")
        if GATE["enforce_thresholds"] and "threshold" in entry and sim < entry["threshold"]:
            problems.append(f"{key}: similarity {sim:.4f} is below its threshold "
                            f"{entry['threshold']:.2f} ({entry['reason']})")
    missing = sorted(k for k in GATE["frames"] if k.startswith(case + "/") and k not in seen)
    problems += [f"{k}: in similarity_gate.json but no such frame" for k in missing]
    assert problems == [], "\n".join(problems)


def test_gate_catches_a_drop(lvgl, tmp_path, monkeypatch):
    """A frame measured below its baseline fails, naming the frame."""
    frames = dict(GATE["frames"])
    frames["features/f_tiny"] = dict(frames["features/f_tiny"], baseline=1.0)
    monkeypatch.setitem(GATE, "frames", frames)
    with pytest.raises(AssertionError, match=r"features/f_tiny: similarity 0\.\d+ is below its baseline 1\.0000"):
        test_similarity_gate("features", lvgl, tmp_path)


def test_gate_file_rules():
    """Every threshold, floor and exception has its reason; a floor is
    below its baseline (it records an investigated drop, never a raise of
    the bar by hand that hides it); baselines stay four-decimal measurements."""
    for key, e in GATE["frames"].items():
        assert set(e) <= {"baseline", "threshold", "reason", "exception", "floor", "floor_reason"}, key
        assert ("threshold" in e) == ("reason" in e), key
        assert ("floor" in e) == ("floor_reason" in e), key
        if "floor" in e:
            assert e["floor"] < e["baseline"], key
        assert round(e["baseline"], 4) == e["baseline"], key
