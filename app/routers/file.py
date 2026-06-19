from fastapi import UploadFile, File, HTTPException, Depends, APIRouter
from app.rag.documents import add_documents
from app.models.tables import  User
from app.dependencies.auth import get_current_user
import os 
import shutil

router = APIRouter()
UPLOAD_DIR = "uploaded_files"

@router.post("/upload")
async def upload_documents(file:UploadFile=File(...), current_user:User=Depends(get_current_user)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="file exists only in pdf")
    if file.size > 10*1024*1024:
        raise HTTPException(status_code=400, detail="file should less than 10 MB")
    tenant_id = str(current_user.id)
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = f"{UPLOAD_DIR}/{tenant_id}_{file.filename}"
    with open(file_path,"wb") as f:
        shutil.copyfileobj(file.file,f)
    add_documents(tenant_id,file_path)
    return{"message":"document uploaded successfully"}