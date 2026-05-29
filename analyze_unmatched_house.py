import ast
import csv
import re
import zipfile
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher


NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def cell_text(cell):
    inline = cell.find(NS + "is")
    if inline is not None:
        return "".join(text.text or "" for text in inline.findall(".//" + NS + "t"))
    value = cell.find(NS + "v")
    return value.text if value is not None and value.text is not None else ""


def column_number(ref):
    letters = "".join(ch for ch in ref if ch.isalpha())
    number = 0
    for letter in letters:
        number = number * 26 + ord(letter.upper()) - 64
    return number - 1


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


def load_master_names():
    with zipfile.ZipFile("house_of_reps_master_final.xlsx") as workbook:
        root = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))

    rows = root.find(NS + "sheetData").findall(NS + "row")
    names = []
    for row in rows[1:]:
        values = {}
        for cell in row.findall(NS + "c"):
            col = column_number(cell.attrib["r"])
            if col in (1, 2, 3, 4):
                values[col] = cell_text(cell)

        for col in (1, 2):
            value = values.get(col, "")
            key = normalize_name(value)
            if key:
                names.append((key, value, values.get(4, ""), values.get(3, "")))
    return names


def load_house_sponsor_map():
    tree = ast.parse(open("app.py", encoding="utf-8-sig").read())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "HOUSE_SPONSOR_NAME_MAP":
                    return ast.literal_eval(node.value)
    return {}


master_keys = {key for key, _value, _state, _constituency in load_master_names()}
sponsor_map = load_house_sponsor_map()
unmatched_names = []

with open("cleaned_house_bills_final.csv", encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        sponsors = [row.get("primary_sponsor_name", "")]
        sponsors.extend((row.get("sponsors_names", "") or "").split(";"))
        for sponsor in sponsors:
            key = normalize_name(sponsor)
            key = sponsor_map.get(key, key)
            if key and key != "executive" and key not in master_keys:
                unmatched_names.append(key)

unmatched_names = sorted(set(unmatched_names))
print(f"Unmatched unique sponsors: {len(unmatched_names)}")

for unmatched in unmatched_names:
    scored = []
    for key, value, state, constituency in load_master_names():
        sequence = SequenceMatcher(None, unmatched, key).ratio()
        tokens = token_score(unmatched, key)
        scored.append((max(sequence, tokens), sequence, tokens, key, value, state, constituency))

    scored.sort(reverse=True, key=lambda item: item[0])
    print(f"\nUNMATCHED: {unmatched}")
    for max_score, sequence, tokens, key, value, state, constituency in scored[:6]:
        print(
            f"  max={max_score:.3f} seq={sequence:.3f} tok={tokens:.3f} | "
            f"{key} | {value} | {state} | {constituency}"
        )
