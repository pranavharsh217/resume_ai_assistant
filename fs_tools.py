
from pathlib import Path
from datetime import datetime
import pymupdf
from docx import Document

BASE_DIR = Path(__file__).resolve().parent
RESUME_DIR = (BASE_DIR / "resumes").resolve()
OUTPUT_DIR = (BASE_DIR / "output").resolve()


def validate_path(filepath, allowed_dir):
    path = Path(filepath)

    if not path.is_absolute():
        path = BASE_DIR / path

    path = path.resolve()
    allowed_dir = Path(allowed_dir).resolve()

    if not path.is_relative_to(allowed_dir):
        raise ValueError("Access denied: Invalid file path.")

    return path


def read_file(filepath: str) -> dict:
    try:
        path = validate_path(filepath, RESUME_DIR)

        if not path.exists() or not path.is_file():
            return {"success": False, "error": "File not found."}

        extension = path.suffix.lower()

        if extension == ".pdf":
            with pymupdf.open(path) as pdf:
                content = "\n".join(
                    page.get_text() for page in pdf
                )

        elif extension == ".txt":
            content = path.read_text(encoding="utf-8")

        elif extension == ".docx":
            document = Document(path)
            content = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )

        else:
            return {
                "success": False,
                "error": "Unsupported file format."
            }

        stat = path.stat()

        return {
            "success": True,
            "content": content,
            "metadata": {
                "filename": path.name,
                "file_type": extension,
                "size_bytes": stat.st_size,
                "modified_date": datetime.fromtimestamp(
                    stat.st_mtime
                ).isoformat()
            }
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def list_files(directory: str, extension: str = None) -> list:
    try:
        path = validate_path(directory, RESUME_DIR)

        if not path.exists() or not path.is_dir():
            return []

        files = []

        for file in path.iterdir():
            if not file.is_file():
                continue

            if extension and file.suffix.lower() != extension.lower():
                continue

            stat = file.stat()

            files.append({
                "name": file.name,
                "size": stat.st_size,
                "modified_date": datetime.fromtimestamp(
                    stat.st_mtime
                ).isoformat()
            })

        return files

    except Exception:
        return []


def write_file(filepath: str, content: str) -> dict:
    try:
        path = validate_path(filepath, OUTPUT_DIR)

        path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "message": "File written successfully.",
            "filepath": str(path)
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def search_in_file(filepath: str, keyword: str) -> dict:
    if not keyword or not keyword.strip():
        return {"success": False, "error": "Keyword cannot be empty."}

    result = read_file(filepath)

    if not result["success"]:
        return result

    content = result["content"]
    matches = []
    search_text = content.lower()
    keyword_lower = keyword.lower().strip()

    start = 0

    while True:
        index = search_text.find(keyword_lower, start)

        if index == -1:
            break

        context_start = max(0, index - 60)
        context_end = min(
            len(content),
            index + len(keyword_lower) + 60
        )

        matches.append({
            "position": index,
            "context": content[context_start:context_end]
        })

        start = index + len(keyword_lower)

    return {
        "success": True,
        "filename": result["metadata"]["filename"],
        "keyword": keyword,
        "total_matches": len(matches),
        "matches": matches
    }
