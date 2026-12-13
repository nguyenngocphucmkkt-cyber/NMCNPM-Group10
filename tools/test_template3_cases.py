import json

from tools.template3_cases import apply_reruns, summary


def test_failed_run_is_not_hidden_by_older_phone_evidence(tmp_path):
    key = "TC-U016-01"
    newer = dict(id=key, ranAt="2026-12-12T12:00:00+07:00", result="Failed")
    phone = dict(id=key, ranAt="2026-12-10T12:00:00+07:00", result="Passed")
    path = tmp_path / "reruns.json"
    path.write_text(json.dumps({"cases": [phone]}), encoding="utf-8")
    assert apply_reruns([newer], path) == [newer]
    assert "0/1 ca đạt" in summary([newer])
    waiting = {**newer, "result": "Chờ PE-Core"}
    assert apply_reruns([waiting], path)[0]["result"] == "Passed"
