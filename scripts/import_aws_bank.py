"""Preview one edition of the AWS practice DOCX as Coach Markdown in a new directory."""
import argparse
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
FIELDS = ("Answer", "What", "Why", "How")
# The historical scenarios test the same decisions as these topic questions.
PAL = dict(zip((f"Q{i:02}" for i in range(1, 16)), (
    "01.05", "01.02", "13.05", "16.01", "14.02", "11.01", "07.01", "05.01",
    "17.01", "05.10", "08.01", "08.02", "17.04", "14.01", "10.09",
), strict=True))


def read_bank(path):
    with ZipFile(path) as archive:
        part = archive.getinfo("word/document.xml")
        if part.file_size > 12_000_000:
            raise ValueError("Document XML exceeds the supported edition size")
        doc = ET.fromstring(archive.read(part))
    topics, entries = {}, {}
    group = current = None
    for para in doc.findall(".//w:body//w:p", NS):
        line = " ".join("".join(n.text or "" for n in para.findall(".//w:t", NS)).split())
        style = para.find("w:pPr/w:pStyle", NS)
        kind = style.get("{%s}val" % NS["w"]) if style is not None else ""
        if kind == "Heading1":
            group, sep, title = line.partition(" | ")
            current = None
            if sep and group.isdecimal():
                if group in topics or group not in {f"{i:02}" for i in range(1, 25)}:
                    raise ValueError(f"Unexpected topic: {group}")
                topics[group] = title
        elif kind == "Heading2":
            current = None
            if group == "Part A" or group in topics:
                match = re.fullmatch(r"(Q\d{2}|\d{2}\.\d{2})\. (.+)", line)
                if not match:
                    raise ValueError(f"Unrecognized source heading: {line}")
                key, title = match.groups()
                if key in entries or not (key in PAL if group == "Part A" else key.startswith(group + ".")):
                    raise ValueError(f"Duplicate or misplaced source ID: {key}")
                current = entries[key] = {"title": title}
        elif current is not None and line:
            label, sep, value = line.partition("|")
            label = label.strip()
            if not sep or label not in (*FIELDS, "Other options") or label in current or not value.strip():
                raise ValueError(f"Unexpected content after {current['title']}: {line}")
            current[label] = value.strip()
    expected = {f"{g:02}.{n:02}" for g in range(1, 25) for n in range(1, 11)} | set(PAL)
    if set(entries) != expected or any(not all(k in row for k in FIELDS) for row in entries.values()):
        raise ValueError("The edition must contain all 255 source IDs and all four answer fields")
    if any("Other options" not in entries[k] for k in PAL):
        raise ValueError("Incomplete PAL source rationale")
    return topics, entries


def preview(source, destination):
    topics, entries = read_bank(source)
    destination.mkdir(parents=True, exist_ok=False)
    variants = {key: pal for pal, key in PAL.items()}
    for group, title in topics.items():
        lines = [f"# {title}", ""]
        for number in range(1, 11):
            key = f"{group}.{number:02}"
            row = entries[key]
            pal = variants.get(key)
            lines += [f"### Q{number}. {row['title']}", f"qid: aws-{key.replace('.', '-')}",
                      f"tags: aws, {title.lower()}" + (", pal" if pal else "")]
            for field, label in zip(FIELDS, ("Answer", "Start here: the concepts", "Why", "How"), strict=True):
                lines += ["", f"**{label}**", row[field]]
            if pal:
                case = entries[pal]
                lines += ["", f"**PAL practice {pal}**", case["title"], "",
                          f"Original answer key: {case['Answer']}", "", case["What"], "",
                          case["Why"], "", case["How"], "", case["Other options"]]
            lines += ["", "**Source and review**", f"{source.name}, {key}" +
                      (f" and Part A {pal}" if pal else "") +
                      ". Imported study material. Independent technical review pending.", ""]
        (destination / f"{group}.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("new_directory", type=Path)
    args = parser.parse_args()
    preview(args.docx, args.new_directory)
