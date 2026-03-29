from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from pathlib import Path
from typing import List
import zipfile
from datetime import datetime
from app.utils import compress_image_to_target_size

app = FastAPI(title="图片压缩服务")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 使用绝对路径确保在Docker中也能正确找到目录
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
DOWNLOAD_DIR = BASE_DIR / "downloads"
UPLOAD_DIR.mkdir(exist_ok=True)
DOWNLOAD_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.post("/compress")
async def compress_files(
    files: List[UploadFile] = File(...),
    target_size_kb: int = Form(...)
):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_dir = DOWNLOAD_DIR / f"session_{timestamp}"
        session_dir.mkdir(exist_ok=True)
        
        compressed_files = []
        failed_files = []
        
        for file in files:
            try:
                file_ext = Path(file.filename).suffix.lower()
                if file_ext not in ['.jpg', '.jpeg', '.png', '.webp']:
                    failed_files.append({"filename": file.filename, "error": "不支持的文件格式"})
                    continue
                
                file_path = UPLOAD_DIR / f"{timestamp}_{file.filename}"
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                
                output_filename = f"compressed_{file.filename}"
                output_path = session_dir / output_filename
                
                compress_image_to_target_size(
                    str(file_path), 
                    str(output_path), 
                    target_size_kb * 1024
                )
                
                compressed_files.append({
                    "original": file.filename,
                    "compressed": output_filename,
                    "original_size": os.path.getsize(file_path),
                    "compressed_size": os.path.getsize(output_path)
                })
                
                os.remove(file_path)
                
            except Exception as e:
                failed_files.append({"filename": file.filename, "error": str(e)})
        
        zip_filename = f"compressed_images_{timestamp}.zip"
        zip_path = DOWNLOAD_DIR / zip_filename
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_info in compressed_files:
                file_path = session_dir / file_info["compressed"]
                zipf.write(file_path, file_info["compressed"])
        
        print(f"[DEBUG] ZIP文件已创建: {zip_path}")
        print(f"[DEBUG] ZIP文件是否存在: {zip_path.exists()}")
        print(f"[DEBUG] 返回的文件名: {zip_filename}")
        
        return JSONResponse({
            "success": True,
            "zip_file": zip_filename,
            "compressed_files": compressed_files,
            "failed_files": failed_files,
            "total_compressed": len(compressed_files),
            "total_failed": len(failed_files)
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = DOWNLOAD_DIR / filename
    print(f"[DEBUG] 尝试下载文件: {file_path}")
    print(f"[DEBUG] 文件是否存在: {file_path.exists()}")
    print(f"[DEBUG] DOWNLOAD_DIR: {DOWNLOAD_DIR}")
    print(f"[DEBUG] DOWNLOAD_DIR内容: {list(DOWNLOAD_DIR.iterdir()) if DOWNLOAD_DIR.exists() else '目录不存在'}")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"文件不存在: {filename}")
    return FileResponse(file_path, filename=filename)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3457)
