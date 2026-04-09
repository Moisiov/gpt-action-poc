import base64
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

app = FastAPI(title="File API POC")

FILES = {
    "pdf": "files/sample.pdf",
    "word": "files/sample.docx",
    "txt": "files/sample.txt",
}

MEDIA_TYPES = {
    "pdf": "application/pdf",
    "word": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "txt": "text/plain",
}


def _read_file(file_type: str) -> bytes:
    path = FILES.get(file_type)
    if path is None:
        raise HTTPException(status_code=400, detail=f"Unknown file type '{file_type}'. Use: pdf, word, txt")
    file = Path(path)
    if not file.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {path}")
    return file.read_bytes()


@app.get("/file/base64/{file_type}")
def get_file_base64(file_type: str):
    data = _read_file(file_type)
    return {
        "file_type": file_type,
        "encoding": "base64",
        "data": base64.b64encode(data).decode("ascii"),
    }


@app.get("/file/binary/{file_type}")
def get_file_binary(file_type: str):
    data = _read_file(file_type)
    return Response(content=data, media_type=MEDIA_TYPES[file_type])
