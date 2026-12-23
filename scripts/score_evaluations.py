"""Score and validate prompt evaluation results across V1, V2, and V3."""

import csv
import json
from pathlib import Path

ALLOWED_CATEGORIES = {
    "Billing & Refunds",
    "Technical Bug",
    "Order & Shipping",
    "Feature Request",
    "Account & Access",
    "Other / Spam",
}

ALLOWED_PRIORITIES = {"Urgent", "High", "Medium", "Low"}
REQUIRED_JSON_KEYS = {"category", "priority", "summary", "reply", "notes"}


def load_dataset(path: Path) -> dict[str, dict[str, str]]:
    """Load the ground-truth customer message dataset keyed by message id."""
    with path.open(newline="", encoding="utf-8") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def parse_v1_label(raw: str) -> tuple[str | None, str | None, bool]:
    """Extract pseudo-labels from V1 prose output; check if raw text is strict JSON."""
    is_json = False
    try:
        parsed = json.loads(raw)
        is_json = isinstance(parsed, dict)
    except json.JSONDecodeError:
        pass

    cat = None
    prio = None
    for part in raw.split("|"):
        part = part.strip()
        if part.startswith("Category:"):
            cat = part.removeprefix("Category:").strip()
        elif part.startswith("Priority:"):
            prio = part.removeprefix("Priority:").strip()
    return cat, prio, is_json


def parse_json_output(raw: str) -> tuple[str | None, str | None, bool]:
    """Parse strict raw JSON output and verify required schema and allowed values."""
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return None, None, False

    if not isinstance(parsed, dict) or not REQUIRED_JSON_KEYS.issubset(parsed.keys()):
        return None, None, False

    cat = parsed.get("category")
    prio = parsed.get("priority")
    valid_labels = cat in ALLOWED_CATEGORIES and prio in ALLOWED_PRIORITIES
    return cat, prio, valid_labels


def evaluate_version(
    rows: list[dict[str, str]],
    dataset: dict[str, dict[str, str]],
    column: str,
    strict_json: bool = True,
) -> dict[str, float | int]:
    """Compute exact format, category, priority, joint, and edge-case scores."""
    total = len(rows)
    format_valid = 0
    cat_exact = 0
    prio_exact = 0
    joint_exact = 0
    edge_total = 0
    edge_joint = 0

    for row in rows:
        truth = dataset[row["id"]]
        is_edge = truth["is_edge_case"].lower() == "true"
        if is_edge:
            edge_total += 1

        raw = row[column]
        if strict_json:
            cat, prio, fmt_ok = parse_json_output(raw)
        else:
            cat, prio, fmt_ok = parse_v1_label(raw)

        if fmt_ok:
            format_valid += 1

        c_ok = cat == truth["expected_category"]
        p_ok = prio == truth["expected_priority"]
        if c_ok:
            cat_exact += 1
        if p_ok:
            prio_exact += 1
        if fmt_ok and c_ok and p_ok:
            joint_exact += 1
            if is_edge:
                edge_joint += 1

    return {
        "total": total,
        "format_valid": format_valid,
        "format_pct": round(100 * format_valid / total, 1),
        "cat_exact": cat_exact,
        "cat_pct": round(100 * cat_exact / total, 1),
        "prio_exact": prio_exact,
        "prio_pct": round(100 * prio_exact / total, 1),
        "joint_exact": joint_exact,
        "joint_pct": round(100 * joint_exact / total, 1),
        "edge_total": edge_total,
        "edge_joint": edge_joint,
        "edge_pct": round(100 * edge_joint / edge_total, 1) if edge_total else 0.0,
    }


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    dataset = load_dataset(root / "dataset" / "customer_messages.csv")
    with (root / "evaluations" / "prompt_comparison.csv").open(
        newline="", encoding="utf-8"
    ) as f:
        rows = list(csv.DictReader(f))

    versions = [
        ("V1 (Baseline)", "v1_output", False),
        ("V2 (Structured Rules)", "v2_output", True),
        ("V3 (Few-Shot + Calibrated)", "v3_output", True),
    ]

    print(
        f"{'Prompt Version':<28} | {'JSON Valid':<12} | {'Category':<12} | {'Priority':<12} | {'Joint Pass':<12} | {'Edge Cases':<12}"
    )
    print("-" * 102)
    for label, col, strict in versions:
        m = evaluate_version(rows, dataset, col, strict_json=strict)
        print(
            f"{label:<28} | "
            f"{m['format_valid']:>2}/{m['total']} ({m['format_pct']:>5}%) | "
            f"{m['cat_exact']:>2}/{m['total']} ({m['cat_pct']:>5}%) | "
            f"{m['prio_exact']:>2}/{m['total']} ({m['prio_pct']:>5}%) | "
            f"{m['joint_exact']:>2}/{m['total']} ({m['joint_pct']:>5}%) | "
            f"{m['edge_joint']:>2}/{m['edge_total']} ({m['edge_pct']:>5}%)"
        )


if __name__ == "__main__":
    main()
