import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from security import get_current_user
import models
import json
from sqlalchemy.orm import Session
from database import get_db
import cloudinary.uploader
import cloudinary_config
from fastapi.responses import RedirectResponse

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

METADATA_FILE = os.path.join(UPLOAD_DIR, "file_metadata.json")

router = APIRouter(prefix="/uploads", tags=["Uploads"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024

@router.post("/")
async def upload_file(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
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

    resource_type = (
        "raw" if file.content_type == "application/pdf"
        else "image"
    )

    upload_result = cloudinary.uploader.upload(
        contents,
        resource_type=resource_type,
        folder="developer-management",
        public_id=f"{uuid.uuid4()}-{safe_filename}",
        overwrite=False
    )

    uploaded_file = models.UploadedFile(
        original_filename=safe_filename,
        public_id=upload_result["public_id"],
        secure_url=upload_result["secure_url"],
        content_type=file.content_type,
        resource_type=resource_type,
        user_id=current_user.id
    )

    db.add(uploaded_file)
    db.commit()
    db.refresh(uploaded_file)

    return {
        "original_filename": uploaded_file.original_filename,
        "saved_filename": uploaded_file.public_id,
        "content_type": uploaded_file.content_type,
        "message": "File uploaded successfully"
    }




@router.get("/")
def get_uploaded_files(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    files = db.query(models.UploadedFile).filter(
        models.UploadedFile.user_id == current_user.id
    ).all()

    return {
        "files": [
            {
                "original_filename": file.original_filename,
                "saved_filename": file.public_id
            }
            for file in files
        ]
    }


@router.get("/download/{saved_filename:path}")
def download_file(
    saved_filename: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    uploaded_file = db.query(models.UploadedFile).filter(
        models.UploadedFile.public_id == saved_filename,
        models.UploadedFile.user_id == current_user.id
    ).first()

    if not uploaded_file:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return RedirectResponse(
        url=uploaded_file.secure_url,
        status_code=302
    )




