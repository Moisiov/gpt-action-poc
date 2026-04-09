import base64
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

app = FastAPI(title="File API POC")

BASE_DIR = Path(__file__).resolve().parent

FILES = {
    "pdf": {
        "path": "files/sample.pdf",
        "media_type": "application/pdf",
    },
    "word": {
        "path": "files/sample.docx",
        "media_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    },
    "txt": {
        "path": "files/sample.txt",
        "media_type": "text/plain",
    },
}


def _read_file(file_type: str) -> tuple[str, bytes, str]:
    normalized_type = file_type.strip().lower()
    file_config = FILES.get(normalized_type)
    if file_config is None:
        raise HTTPException(status_code=400, detail=f"Unknown file type '{file_type}'. Use: pdf, word, txt")

    file_path = BASE_DIR / file_config["path"]
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")

    try:
        data = file_path.read_bytes()
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read file: {file_path}") from exc

    return normalized_type, data, file_config["media_type"]


@app.get("/file/base64/{file_type}")
def get_file_base64(file_type: str):
    normalized_type, data, _ = _read_file(file_type)
    return {
        "file_type": normalized_type,
        "encoding": "base64",
        "data": base64.b64encode(data).decode("ascii"),
    }


@app.get("/file/binary/{file_type}")
def get_file_binary(file_type: str):
    _, data, media_type = _read_file(file_type)
    return Response(content=data, media_type=media_type)
