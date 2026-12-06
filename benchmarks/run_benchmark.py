
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_PATH = PROJECT_ROOT / "backend"

sys.path.insert(0, str(BACKEND_PATH))

from app.extractor import extract_actions


def normalize(value):
    if value is None:
        return ""
    return " ".join(str(value).lower().split()).strip()


def action_matches(expected, actual):
    return (
        normalize(expected["action"]) == normalize(actual["action"])
        and normalize(expected.get("owner")) == normalize(actual.get("owner"))
        and normalize(expected.get("deadline")) == normalize(actual.get("deadline"))
        and normalize(expected.get("commitment_type"))
        == normalize(actual.get("commitment_type"))
    )


def run_benchmark():
    test_file = Path(__file__).parent / "test_cases.json"

    with open(test_file, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    true_positives = 0
    false_positives = 0
    false_negatives = 0
    verified_evidence = 0
    total_extracted = 0

    print("\n========== MEETMIND AI BENCHMARK ==========\n")

    for test in test_cases:
        expected_actions = test["expected_actions"]
        extracted_actions = extract_actions(test["transcript"])

        matched_actual = set()
        matched_expected = set()

        for expected_index, expected in enumerate(expected_actions):
            for actual_index, actual in enumerate(extracted_actions):
                if actual_index in matched_actual:
                    continue

                if action_matches(expected, actual):
                    matched_expected.add(expected_index)
                    matched_actual.add(actual_index)
                    true_positives += 1
                    break

        test_false_positives = [
            item for index, item in enumerate(extracted_actions)
            if index not in matched_actual
        ]

        test_false_negatives = [
            item for index, item in enumerate(expected_actions)
            if index not in matched_expected
        ]

        false_positives += len(test_false_positives)
        false_negatives += len(test_false_negatives)

        for item in extracted_actions:
            total_extracted += 1
            if item.get("evidence", {}).get("verified") is True:
                verified_evidence += 1

        print(f"\nTest: {test['id']} - {test['meeting_title']}")
        print(f"Expected actions: {len(expected_actions)}")
        print(f"Extracted actions: {len(extracted_actions)}")
        print(f"Correct matches: {len(matched_expected)}")

        if test_false_positives:
            print("\nFALSE POSITIVES (extra extracted actions):")
            for item in test_false_positives:
                print(f"  - {item['action']} | Owner: {item['owner']}")

        if test_false_negatives:
            print("\nFALSE NEGATIVES (missed expected actions):")
            for item in test_false_negatives:
                print(f"  - {item['action']} | Owner: {item['owner']}")

        if not test_false_positives and not test_false_negatives:
            print("Result: All expected actions matched.")

    precision = (
        true_positives / (true_positives + false_positives)
        if true_positives + false_positives else 0
    )

    recall = (
        true_positives / (true_positives + false_negatives)
        if true_positives + false_negatives else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    evidence_rate = (
        verified_evidence / total_extracted
        if total_extracted else 0
    )

    print("\n=============== FINAL RESULTS ===============")
    print(f"True Positives:       {true_positives}")
    print(f"False Positives:      {false_positives}")
    print(f"False Negatives:      {false_negatives}")
    print(f"Precision:            {precision:.2%}")
    print(f"Recall:               {recall:.2%}")
    print(f"F1 Score:             {f1:.2%}")
    print(f"Evidence Verified:    {evidence_rate:.2%}")
    print("=============================================")


if __name__ == "__main__":
    run_benchmark()
