"""Тесты чтения документов для GUI (.docx через zip/XML, .txt с fallback).

.docx собирается прямо в тесте минимальным zip-архивом — бинарные фикстуры
в репозитории не нужны. tmp_path создаётся внутри basetemp, поэтому тесты
запускаются с --basetemp вне заблокированной системной папки.
"""

import zipfile

import pytest

from reqcopilot.documents import DocumentError, read_document


def make_docx(tmp_path, paragraphs, name="doc.docx"):
    path = tmp_path / name
    body = "".join(
        f'<w:p><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
        for text in paragraphs
    )
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body}</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", document)
    return path


def test_docx_paragraphs_are_joined(tmp_path):
    path = make_docx(tmp_path, ["Первая строка", "Вторая строка"])
    assert read_document(path) == "Первая строка\nВторая строка"


def test_docx_keeps_text_inside_paragraph(tmp_path):
    path = make_docx(tmp_path, ["Требование N1: быстрый поиск"])
    assert "Требование N1: быстрый поиск" in read_document(path)


def test_txt_utf8(tmp_path):
    path = tmp_path / "doc.txt"
    path.write_text("Требование: быстрый поиск", encoding="utf-8")
    assert read_document(path) == "Требование: быстрый поиск"


def test_txt_cp1251_fallback(tmp_path):
    path = tmp_path / "doc.txt"
    path.write_bytes("Требование: быстрый поиск".encode("cp1251"))
    assert read_document(path) == "Требование: быстрый поиск"


def test_doc_extension_rejected(tmp_path):
    path = tmp_path / "doc.doc"
    path.write_text("x", encoding="utf-8")
    with pytest.raises(DocumentError, match=".doc"):
        read_document(path)


def test_unsupported_extension_rejected(tmp_path):
    path = tmp_path / "doc.pdf"
    path.write_text("x", encoding="utf-8")
    with pytest.raises(DocumentError):
        read_document(path)


def test_broken_docx_rejected(tmp_path):
    path = tmp_path / "broken.docx"
    path.write_bytes(b"not a zip")
    with pytest.raises(DocumentError):
        read_document(path)
