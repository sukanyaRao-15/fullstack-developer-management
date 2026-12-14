import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from security import get_current_user
import models
import json

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

METADATA_FILE = os.path.join(UPLOAD_DIR, "file_metadata.json")

router = APIRouter(prefix="/uploads", tags=["Uploads"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024

@router.post("/")
async def upload_file(file: UploadFile = File(...),current_user: models.User = Depends(get_current_user)):

    contents = await file.read(MAX_FILE_SIZE + 1)

    if not contents:
            raise HTTPException(
            status_code=400,
            detail="Empty file"
        )
    
    filename_extension = os.path.splitext(file.filename)[1].lower()

    allowed_extensions = {
        ".jpeg",
        ".jpg",
        ".png",
        ".pdf" 
        }
    
    if filename_extension not in allowed_extensions:
            raise HTTPException(
            status_code=400,
            detail="Unsupported file extension"
        )
    
    extension_to_content_type = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg"
    }

    expected_type = extension_to_content_type.get(filename_extension)

    if expected_type != file.content_type:
     raise HTTPException(
        status_code=400,
        detail="File extension and content type do not match"
        )

    if len(contents) > MAX_FILE_SIZE:
         raise HTTPException(
            status_code=413,
            detail="File too large. Maximum size is 5 MB"
        )

    if file.content_type == "application/pdf" and not contents.startswith(b"%PDF-"):
        raise HTTPException(
                status_code=400, 
                detail="Invalid PDF file"
             )
    if file.content_type == "image/png" and not contents.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(
            status_code=400, 
            detail="Invalid PNG file"
            )
    if file.content_type == "image/jpeg" and not contents.startswith(b"\xFF\xD8\xFF"):
            raise HTTPException(
                status_code=400, 
                detail="Invalid JPEG file"
                )

   
    allowed_types = {
        "image/jpeg",
        "image/png",
        "application/pdf" 
        }
    if file.content_type not in allowed_types:
     raise HTTPException(
        status_code=400,
        detail="unsupported file"
    )
    
    safe_filename = os.path.basename(file.filename)

    unique_filename = f"{uuid.uuid4()}-{safe_filename}"

    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
            f.write(contents)
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            metadata = json.load(f)
    else:
        metadata = {}

    metadata[unique_filename] = safe_filename

    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=4)

    return {
        "original_filename": file.filename,
        "saved_filename": unique_filename,
        "content_type": file.content_type,
        "message":"file uploaded successfully",
    }


@router.get("/")
def get_uploaded_files(
    current_user: models.User = Depends(get_current_user)
):
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            metadata = json.load(f)
    else:
        metadata = {}

    files = []

    for saved_filename in os.listdir(UPLOAD_DIR):
        if saved_filename == "file_metadata.json":
            continue

        original_filename = metadata.get(saved_filename)

        if original_filename is None:
            try:
                uuid.UUID(saved_filename[:36])
                original_filename = saved_filename[37:]
            except (ValueError, IndexError):
                original_filename = saved_filename

        files.append({
            "original_filename": original_filename,
            "saved_filename": saved_filename
        })
    return {
        "files": files
    }

@router.get("/download/{saved_filename}")
def download_file(
    saved_filename: str,
    current_user: models.User = Depends(get_current_user)
):
    safe_filename = os.path.basename(saved_filename)

    if safe_filename != saved_filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            metadata = json.load(f)
    else:
        metadata = {}

    original_filename = metadata.get(
        safe_filename,
        safe_filename[37:] if len(safe_filename) > 37 else safe_filename
    )

    return FileResponse(
        path=file_path,
        filename=original_filename
    )




