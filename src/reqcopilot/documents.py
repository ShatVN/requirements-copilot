import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

WORD_NAMESPACE = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SUPPORTED_EXTENSIONS = {".docx", ".txt"}


class DocumentError(Exception):
    pass


def read_document(path: str | Path) -> str:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".doc":
        raise DocumentError(
            f"Старый формат .doc не поддерживается: сохраните «{path.name}» "
            "как .docx или .txt"
        )
    if suffix not in SUPPORTED_EXTENSIONS:
        shown = suffix or "без расширения"
        raise DocumentError(f"Формат {shown} не поддерживается. Выберите файл .docx или .txt")
    if suffix == ".docx":
        return _read_docx(path)
    return _read_txt(path)


def _read_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
    except zipfile.BadZipFile as exc:
        raise DocumentError(
            f"Файл «{path.name}» не является документом Word (.docx) или повреждён"
        ) from exc
    except KeyError as exc:
        raise DocumentError(f"В «{path.name}» нет текста документа Word") from exc
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise DocumentError(f"Не удалось разобрать «{path.name}»: документ повреждён") from exc
    paragraphs = []
    for paragraph in root.iter(f"{WORD_NAMESPACE}p"):
        text = "".join(node.text or "" for node in paragraph.iter(f"{WORD_NAMESPACE}t"))
        paragraphs.append(text)
    return "\n".join(paragraphs)


def _read_txt(path: Path) -> str:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        try:
            return raw.decode("cp1251")
        except UnicodeDecodeError as exc:
            raise DocumentError(
                f"Не удалось прочитать «{path.name}»: файл не в UTF-8 и не в cp1251"
            ) from exc
