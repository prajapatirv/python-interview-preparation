"""Exercise the DOCX import contract independently of the supplied local binary."""
import runpy
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

IMPORTER = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/import_aws_bank.py"))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def edition(path, *, omit_last_how=False):
    doc = ET.Element(W + "document")
    body = ET.SubElement(doc, W + "body")

    def paragraph(value, style=None):
        para = ET.SubElement(body, W + "p")
        if style:
            props = ET.SubElement(para, W + "pPr")
            ET.SubElement(props, W + "pStyle", {W + "val": style})
        ET.SubElement(ET.SubElement(para, W + "r"), W + "t").text = value

    for group in range(25):
        paragraph(f"{group:02} | Topic {group}" if group else "Part A | PAL practice questions", "Heading1")
        for n in range(1, 11 if group else 16):
            key = f"{group:02}.{n:02}" if group else f"Q{n:02}"
            paragraph(f"{key}. Study question {key}", "Heading2")
            fields = ["Answer", "What", "Why", "How"] if group else ["Answer", "What", "Why", "How", "Other options"]
            for field in fields:
                if not (omit_last_how and key == "24.10" and field == "How"):
                    paragraph(f"{field} | Sample {field} for {key}")
    with ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", ET.tostring(doc, encoding="utf-8"))


def test_preview_retains_source_variants_and_protects_existing_directory(tmp_path):
    source, dest = tmp_path / "fixture.docx", tmp_path / "preview"
    edition(source)
    IMPORTER["preview"](source, dest)
    assert len(list(dest.glob("*.md"))) == 24
    first = (dest / "01.md").read_text(encoding="utf-8")
    assert "qid: aws-01-05" in first and "PAL practice Q01" in first
    with pytest.raises(FileExistsError):
        IMPORTER["preview"](source, dest)


def test_incomplete_edition_does_not_write_partial_preview(tmp_path):
    source, dest = tmp_path / "fixture.docx", tmp_path / "preview"
    edition(source, omit_last_how=True)
    with pytest.raises(ValueError, match="answer fields"):
        IMPORTER["preview"](source, dest)
    assert not dest.exists()
