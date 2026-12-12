"""Điền danh sách và đặc tả test case của Template3 từ kết quả chạy.

Usage: python tools/template3_cases.py [--results reports/Template3/evidence/integrated-pe/results.json]
                                       [--reruns reports/Template3/evidence/reruns/results.json]
Input:  tệp kết quả do tests/e2e/acceptance.py ghi; tệp ca chạy lại với dịch vụ thật (nếu có)
        thay Context, Input, Test steps, Actual Output và Result của đúng các ca đó.
Output: phần nằm giữa các cặp dấu <!-- cases:... --> trong Template3-KiemThu.md.
Không sửa tay phần giữa hai dấu; chạy lại script sau mỗi lần nghiệm thu.
"""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/Template3/Template3-KiemThu.md"
FUNCTIONS = {
    "U002": "Đăng nhập bằng email",
    "U006": "Tải ảnh lên",
    "U011": "Tạo album trực tiếp",
    "U016": "Tìm kiếm trực tiếp",
    "U018": "Tạo album qua tác nhân",
}


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def use_case(case):
    return case["id"].split("-")[1]


def case_list(cases):
    lines = ["| STT | Tên test case | Đối tượng | Ý nghĩa |", "|:---:|---|---|---|"]
    for number, case in enumerate(cases, 1):
        target = f"{use_case(case)} {FUNCTIONS[use_case(case)]}"
        lines.append(f"| {number} | {case['id']} {cell(case['title'])} | {target} | {cell(case['expected'])} |")
    return "::: {.spec-table .case-list}\n\n" + "\n".join(lines) + "\n\n:::"


def specifications(cases):
    blocks, current = [], None
    for case in cases:
        if use_case(case) != current:
            current = use_case(case)
            number = list(FUNCTIONS).index(current) + 1
            blocks.append(f"### 4.{number}. {current} – {FUNCTIONS[current]}")
        steps = [step.strip() for step in case["steps"].rstrip(".").split("→")]
        steps = "<br>".join(f"{i}. {step[0].upper()}{step[1:]}." for i, step in enumerate(steps, 1))
        rows = [
            ("Test case", f"**{case['id']}** – {case['title']}"),
            ("Related Use case", f"{current} – {FUNCTIONS[current]}"),
            ("Context", case["context"]),
            ("Input Data", case["input"]),
            ("Expected Output", case["expected"]),
            ("Test steps", steps),
            ("Actual Output", case["actual"]),
            ("Result", f"**{case['result']}**"),
        ]
        table = ["| Mục | Nội dung |", "|---|---|"] + [f"| {name} | {cell(value)} |" for name, value in rows]
        blocks.append("::: {.spec-table .case-spec}\n\n" + "\n".join(table) + "\n\n:::")
    return "\n\n".join(blocks)


def summary(cases):
    results = sorted({case["result"] for case in cases}, key=lambda r: (r != "Passed", r))
    lines = ["| Chức năng | Số ca | " + " | ".join(results) + " |", "|---|:---:|" + ":---:|" * len(results)]
    for code, name in FUNCTIONS.items():
        counts = Counter(case["result"] for case in cases if use_case(case) == code)
        lines.append(f"| {code} {name} | {sum(counts.values())} | " + " | ".join(str(counts[r]) for r in results) + " |")
    total = Counter(case["result"] for case in cases)
    lines.append(f"| **Tổng** | **{len(cases)}** | " + " | ".join(f"**{total[r]}**" for r in results) + " |")
    verdict = f"{total['Passed']}/{len(cases)} ca đạt trong các lượt chạy có bằng chứng."
    return verdict + "\n\n::: {.spec-table .case-summary}\n\n" + "\n".join(lines) + "\n\n:::"


def environment(data):
    finished = datetime.fromisoformat(data["finishedAt"])
    changed = f" và các bản sửa lỗi ngày {finished:%d/%m/%Y}" if data["uncommittedChanges"] else ""
    database = data["database"]
    versions = [re.search(rf"{prefix} (\d+[.\d]*)", database, re.I).group(1)
                for prefix in ("PostgreSQL", "postgis", "vector")]
    rows = [
        ("Phiên bản mã", f"Commit `{data['baseCommit'][:7]}`{changed}"),
        ("Thời gian chạy", f"{finished:%d/%m/%Y, %H:%M}"),
        ("Cơ sở dữ liệu", "PostgreSQL {}, PostGIS {}, pgvector {}".format(*versions)),
        ("Thành phần thật", ", ".join(data["real"]) + f", ranh giới {data.get('provinceCount', 34)} tỉnh"),
        ("Dịch vụ giả lập", ". ".join(data["substituted"].values()) + "."),
    ]
    table = ["| Mục | Giá trị |", "|---|---|"] + [f"| {a} | {cell(b)} |" for a, b in rows]
    return "::: {.spec-table .case-spec}\n\n" + "\n".join(table) + "\n\n:::"


def apply_reruns(cases, path):
    if not path.exists():
        return cases
    reruns = {case["id"]: case for case in json.loads(path.read_text(encoding="utf-8"))["cases"]}
    unknown = set(reruns) - {case["id"] for case in cases}
    if unknown:
        raise SystemExit(f"Ca chạy lại không có trong kết quả: {sorted(unknown)}")
    fields = ("context", "input", "steps", "actual", "result", "ranAt")
    merged = []
    for case in cases:
        rerun = reruns.get(case["id"])
        if rerun and case["result"] in {"Passed", "Failed"}:
            newer = datetime.fromisoformat(case["ranAt"]) > datetime.fromisoformat(rerun["ranAt"])
            tied_failure = case["ranAt"] == rerun["ranAt"] and case["result"] == "Failed"
            if newer or tied_failure:
                rerun = None
        merged.append({**case, **{k: v for k, v in (rerun or {}).items() if k in fields}})
    return merged


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=ROOT / "reports/Template3/evidence/integrated-pe/results.json")
    parser.add_argument("--reruns", type=Path, default=ROOT / "reports/Template3/evidence/reruns/results.json")
    args = parser.parse_args()
    data = json.loads(args.results.read_text(encoding="utf-8"))
    cases = apply_reruns(data["cases"], args.reruns)
    ui_path = ROOT / "reports/Template3/evidence/local-stack/ui.json"
    ui = json.loads(ui_path.read_text(encoding="utf-8"))
    cases = [{**case, **ui[case["id"]]} if case["result"] == "Chưa chạy" and case["id"] in ui else case
             for case in cases]
    parts = {
        "list": case_list(cases),
        "specs": specifications(cases),
        "summary": summary(cases),
        "environment": environment(data),
    }
    text = REPORT.read_text(encoding="utf-8")
    for name, content in parts.items():
        pattern = rf"(<!-- cases:{name} -->).*?(<!-- /cases:{name} -->)"
        text, found = re.subn(pattern, lambda m: f"{m[1]}\n\n{content}\n\n{m[2]}", text, flags=re.S)
        if found != 1:
            raise SystemExit(f"Thiếu cặp dấu cases:{name} trong {REPORT.name}")
    REPORT.write_text(text, encoding="utf-8", newline="\n")
    print(f"Đã điền {len(cases)} ca vào {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
