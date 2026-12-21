"""Compare the two 2026 Florida science DOCX files from Ref-20438.

Run in an empty private directory. Outputs include source text.
Python 3.10+ with no third-party dependencies.
"""
import argparse
from collections import Counter
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
CODE = re.compile(r"^SC\.(\w+)\. *(\w+)\.(\d+)\.(\d+)\b")


def text(node):
    chunks = []
    for element in node.iter():
        if element.tag == W + "t":
            chunks.append(element.text or "")
        elif element.tag in (W + "br", W + "tab"):
            chunks.append(" ")
    return " ".join("".join(chunks).split())


def read(path):
    with ZipFile(path) as doc:
        tree = ET.fromstring(doc.read("word/document.xml"))
        rels = ET.fromstring(doc.read("word/_rels/document.xml.rels"))
        targets = {rel.get("Id"): rel.get("Target") for rel in rels}
        body = [t for p in tree.iter(W + "p") if (t := text(p))]
        tables = [tuple(text(c) for c in table.iter(W + "tc"))
                  for table in tree.iter(W + "tbl")]
        links = [(text(h), h.get(W + "anchor") or targets.get(h.get(RID)))
                 for h in tree.iter(W + "hyperlink")]
        fields = [f.text for f in tree.iter(W + "instrText")]
        notes = [(part, text(ET.fromstring(doc.read(part))))
                 for part in sorted(doc.namelist())
                 if re.fullmatch(r"word/(?:header|footer|endnotes|footnotes).*\.xml", part)]
    rows = [("SC." + ".".join(m.groups()), line[m.end():].strip())
            for line in body if (m := CODE.match(line))]
    codes = Counter(code for code, _ in rows if not code.startswith("SC.K12."))
    print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())
    print("Grade-band rows, unique codes, K12 rows:",
          codes.total(), len(codes), len(rows) - codes.total())
    print("Repeated codes:", [code for code in codes if codes[code] > 1])
    return dict(body=body, tables=tables, links=links, fields=fields, notes=notes,
                codes=[code for code, _ in rows], statements=[s for _, s in rows])


def compare(before, after):
    for key, a in before.items():
        b = after[key]
        diffs = []
        for op, i, j, k, end in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op != "equal":
                diffs.append(dict(proposed_start=i+1, adopted_start=k+1,
                                  proposed=a[i:j], adopted=b[k:end]))
        print(key, len(a), len(b), "change groups:", len(diffs))
        if key == "codes" and len(a) == len(b):
            print("Code changes by position:", [(x, y) for x, y in zip(a, b) if x != y])
        with Path(key + "-diff.json").open("x", encoding="utf-8") as output:
            json.dump(diffs, output, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proposal", type=Path)
    parser.add_argument("adopted", type=Path)
    args = parser.parse_args()
    compare(read(args.proposal), read(args.adopted))
