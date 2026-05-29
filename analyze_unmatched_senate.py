import ast
import csv
import re
from difflib import SequenceMatcher

import pandas as pd


def normalize_name(name):
    name = str(name).lower()
    name = re.sub(
        r"\b(senator|sen|hon|rt|dr|mr|mrs|ms|prof|chief|alhaji|alh|engr|arc|barr)\b\.?",
        " ",
        name,
    )
    name = re.sub(r"[^a-z ]+", " ", name)
    return " ".join(name.split())


def token_score(left, right):
    left_tokens = set(left.split())
    right_tokens = set(right.split())
    if not left_tokens or not right_tokens:
        return 0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


def load_senator_names():
    names = []
    with open("senators_full_joined(in) (1).csv", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            for column in ["By (Senator)", "Official Name"]:
                value = row.get(column, "")
                key = normalize_name(value)
                if key and key not in {"apc", "pdp", "lp", "sdp", "nnpp", "tbd"}:
                    names.append(
                        (
                            key,
                            value,
                            row.get("State", ""),
                            row.get("District", ""),
                        )
                    )
    return names


def load_senate_sponsor_map():
    tree = ast.parse(open("app.py", encoding="utf-8-sig").read())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "SENATE_SPONSOR_NAME_MAP":
                    return ast.literal_eval(node.value)
    return {}


senator_names = load_senator_names()
senator_keys = {key for key, _value, _state, _district in senator_names}
senate_sponsor_map = load_senate_sponsor_map()
bills = pd.read_excel("cleaned_hreps_bills_final.xlsx", sheet_name="in")

primary_unmatched = []
any_unmatched = {}

for _, row in bills.iterrows():
    primary = row.get("primary_sponsor_name", "")
    primary_key = normalize_name(primary)
    primary_key = senate_sponsor_map.get(primary_key, primary_key)
    if primary_key and primary_key != "executive" and primary_key not in senator_keys:
        primary_unmatched.append((primary_key, primary, row.get("bill_id", ""), row.get("title", "")))

    sponsors = [primary]
    sponsors.extend(str(row.get("sponsors_names", "") or "").split(";"))
    for sponsor in sponsors:
        key = normalize_name(sponsor)
        key = senate_sponsor_map.get(key, key)
        if key and key != "executive" and key not in senator_keys:
            any_unmatched.setdefault(key, sponsor)

print(f"Total Senate bills: {len(bills)}")
print(f"Unmatched primary sponsor bill rows: {len(primary_unmatched)}")
print(f"Unmatched unique sponsor/co-sponsor names: {len(any_unmatched)}")

if primary_unmatched:
    print("\nPrimary sponsor unmatched details:")
    for key, raw, bill_id, title in primary_unmatched[:25]:
        print(f"  {bill_id} | {raw} => {key} | {title}")

for unmatched, raw in sorted(any_unmatched.items()):
    scored = []
    for key, value, state, district in senator_names:
        sequence = SequenceMatcher(None, unmatched, key).ratio()
        tokens = token_score(unmatched, key)
        scored.append((max(sequence, tokens), sequence, tokens, key, value, state, district))

    scored.sort(reverse=True, key=lambda item: item[0])
    print(f"\nUNMATCHED: {raw} => {unmatched}")
    for max_score, sequence, tokens, key, value, state, district in scored[:6]:
        print(
            f"  max={max_score:.3f} seq={sequence:.3f} tok={tokens:.3f} | "
            f"{value} | {state} | {district}"
        )
