from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
import base64
import io
import logging
import os
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional

from cloaking import apply_cloak, compute_metrics
from detection import detect_cloak

# Load environment variables
load_dotenv()

# Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
MAX_IMAGE_SIZE = int(os.getenv("MAX_IMAGE_SIZE", 20971520))  # 20MB
DEVICE = os.getenv("DEVICE", "cpu")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# Logging setup
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Privacy Cloak API",
    description="Adversarial image perturbation for privacy protection",
    version="1.0.0",
    docs_url="/docs" if ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if ENVIRONMENT == "development" else None,
)

# Middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS configuration
cors_origins = os.getenv("CORS_ORIGINS", "").split(",") if os.getenv("CORS_ORIGINS") else [
    "http://localhost:3000",
    "http://localhost:3001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in cors_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HEALTH & UTILITY ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "environment": ENVIRONMENT,
        "timestamp": datetime.now().isoformat(),
        "device": DEVICE,
    }


@app.get("/")
async def root():
    """API info."""
    return {
        "name": "Privacy Cloak API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


# ============================================================================
# IMAGE PROCESSING ENDPOINTS
# ============================================================================

@app.post("/api/cloak")
async def cloak_image(
    file: UploadFile = File(...),
    intensity: int = 50,
    protect_faces: bool = True,
):
    """
    Apply adversarial cloaking to an image.
    
    Args:
        file: Image file (JPG, PNG, WebP)
        intensity: Perturbation strength (1-100)
        protect_faces: Whether to protect faces from modification
    
    Returns:
        JSON with cloaked image (base64) and metrics
    """
    try:
        # Validate intensity
        if not 1 <= intensity <= 100:
            raise HTTPException(status_code=400, detail="Intensity must be 1-100")
        
        # Read file content
        content = await file.read()
        
        # Check file size
        if len(content) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max: {MAX_IMAGE_SIZE / 1024 / 1024:.0f}MB"
            )
        
        # Validate file type
        valid_types = ["image/jpeg", "image/png", "image/webp"]
        if file.content_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Supported: JPG, PNG, WebP"
            )
        
        logger.info(f"Processing image: {file.filename} ({len(content)} bytes, intensity: {intensity})")
        
        # Apply cloaking
        result = apply_cloak(
            image_bytes=content,
            intensity=intensity,
            protect_faces=protect_faces,
            device=DEVICE,
        )
        
        # Convert cloaked image to base64
        img_bytes = io.BytesIO()
        result["image"].save(img_bytes, format="PNG")
        img_base64 = base64.b64encode(img_bytes.getvalue()).decode()
        
        logger.info(f"Success: {file.filename} - PSNR: {result['psnr']:.2f}, Modified: {result['modified_pixels']}")
        
        return JSONResponse(
            content={
                "success": True,
                "cloaked_image": img_base64,
                "metrics": {
                    "psnr": round(result["psnr"], 2),
                    "ssim": round(result["ssim"], 4),
                    "pixels_modified": result["modified_pixels"],
                    "total_pixels": result["total_pixels"],
                    "perturbation_strength": round(intensity / 100 * 0.005, 6),
                    "faces_protected": result["faces_count"],
                    "processing_time_ms": int(result["processing_time"] * 1000),
                },
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.post("/api/batch")
async def batch_cloak(
    files: list[UploadFile] = File(...),
    intensity: int = 50,
    protect_faces: bool = True,
):
    """
    Process multiple images in sequence.
    
    Args:
        files: List of image files
        intensity: Perturbation strength (1-100)
        protect_faces: Whether to protect faces
    
    Returns:
        List of results for each image
    """
    if len(files) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 images per batch")
    
    results = []
    
    for idx, file in enumerate(files):
        try:
            # Skip empty files
            content = await file.read()
            if not content:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": "Empty file",
                })
                continue
            
            # Process file
            result = apply_cloak(
                image_bytes=content,
                intensity=intensity,
                protect_faces=protect_faces,
                device=DEVICE,
            )
            
            # Convert to base64
            img_bytes = io.BytesIO()
            result["image"].save(img_bytes, format="PNG")
            img_base64 = base64.b64encode(img_bytes.getvalue()).decode()
            
            results.append({
                "filename": file.filename,
                "success": True,
                "cloaked_image": img_base64,
                "metrics": {
                    "psnr": round(result["psnr"], 2),
                    "ssim": round(result["ssim"], 4),
                    "pixels_modified": result["modified_pixels"],
                    "faces_protected": result["faces_count"],
                },
            })
            
            logger.info(f"Batch [{idx+1}/{len(files)}]: {file.filename} ✓")
        
        except Exception as e:
            logger.error(f"Batch [{idx+1}/{len(files)}]: {file.filename} failed - {str(e)}")
            results.append({
                "filename": file.filename,
                "success": False,
                "error": str(e),
            })
    
    return JSONResponse(content={"results": results, "total": len(files)})


@app.post("/api/detect")
async def detect_image(file: UploadFile = File(...)):
    """
    Analyze an image for cloaking signatures.
    
    Args:
        file: Image file to analyze
    
    Returns:
        JSON with detection metrics and verdict
    """
    try:
        content = await file.read()
        
        if len(content) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max: {MAX_IMAGE_SIZE / 1024 / 1024:.0f}MB"
            )
        
        logger.info(f"Analyzing: {file.filename}")
        
        # Run detection
        result = detect_cloak(content)
        
        logger.info(f"Detection complete: {file.filename} - Verdict: {result['verdict']}")
        
        return JSONResponse(
            content={
                "success": True,
                "filename": file.filename,
                "analysis": {
                    "noise_signature": round(result["noise_signature"], 2),
                    "entropy_delta": round(result["entropy_delta"], 4),
                    "color_correlation": round(result["color_correlation"], 4),
                    "confidence": round(result["confidence"], 2),
                    "verdict": result["verdict"],
                    "details": result["details"],
                },
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Detection failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# ============================================================================
# UTILITY ENDPOINTS
# ============================================================================

@app.get("/api/config")
async def get_config():
    """Get API configuration (for frontend)."""
    return {
        "max_file_size": MAX_IMAGE_SIZE,
        "supported_formats": ["image/jpeg", "image/png", "image/webp"],
        "intensity_range": [1, 100],
        "ssim_target": 0.98,
        "device": DEVICE,
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    logger.warning(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Catch-all exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error"},
    )


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"🚀 Starting Privacy Cloak API")
    logger.info(f"   Environment: {ENVIRONMENT}")
    logger.info(f"   Device: {DEVICE}")
    logger.info(f"   Max image size: {MAX_IMAGE_SIZE / 1024 / 1024:.0f}MB")
    logger.info(f"   Server: http://{API_HOST}:{API_PORT}")
    logger.info(f"   Docs: http://{API_HOST}:{API_PORT}/docs")
    
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=(ENVIRONMENT == "development"),
        log_level=LOG_LEVEL.lower(),
    )
