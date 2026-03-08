# Setup Instructions

Complete step-by-step guide to set up Privacy Cloak locally.

## Prerequisites

### System Requirements
- **OS**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18+)
- **RAM**: 4GB minimum (8GB recommended)
- **GPU**: Optional (NVIDIA CUDA for faster processing)

### Required Software
- **Node.js**: 18.0.0 or higher ([Download](https://nodejs.org/))
- **Python**: 3.10 or higher ([Download](https://www.python.org/))
- **Git**: ([Download](https://git-scm.com/))
- **Docker** (Optional): For containerized setup ([Download](https://www.docker.com/))

## Installation Methods

## Method 1: Local Development (No Docker)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/privacy-cloak.git
cd privacy-cloak
```

### Step 2: Backend Setup

#### Create Python Virtual Environment

**On Windows:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

#### Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If installing PyTorch with GPU support:
```bash
# NVIDIA CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Or for CPU only (included in requirements.txt)
```

#### Create Environment File

Create `backend/.env`:
```env
API_HOST=0.0.0.0
API_PORT=8000
MAX_IMAGE_SIZE=20971520
DEVICE=cpu
LOG_LEVEL=INFO
```

#### Test Backend

```bash
python main.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit http://localhost:8000/docs to see API docs.

**Keep this terminal running** for Step 4.

### Step 3: Frontend Setup

**In a new terminal:**

```bash
cd frontend
npm install
```

#### Create Environment File

Create `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAX_FILE_SIZE=20971520
NEXT_PUBLIC_APP_NAME=Privacy Cloak
```

#### Start Development Server

```bash
npm run dev
```

Expected output:
```
▲ Next.js 14.0.4
  - Local:        http://localhost:3000
```

### Step 4: Access the Application

1. Open http://localhost:3000 in your browser
2. You should see the Privacy Cloak interface
3. Both backend and frontend terminals should show no errors

### Testing

#### Test Image Upload

1. Find a test image (JPG or PNG)
2. Drag and drop it into the upload area
3. Click "Apply Cloak"
4. Verify the cloaked image appears in 2–3 seconds

#### Test Batch Processing

1. Have 3–5 test images ready
2. Click the "Batch" tab
3. Upload multiple files
4. Monitor progress and download results

#### Test API Directly

```bash
# From backend directory, in a third terminal
curl -X POST http://localhost:8000/api/cloak \
  -H "Content-Type: application/json" \
  -d '{"intensity": 50}'
```

## Method 2: Docker Setup

### Prerequisites
- Docker Desktop ([Download](https://www.docker.com/products/docker-desktop))
- 4GB Docker memory allocation

### Step 1: Build and Run

```bash
cd privacy-cloak
docker-compose up --build
```

This will:
- Build frontend image
- Build backend image
- Start both services
- Open http://localhost:3000 automatically

### Step 2: Verify Services

```bash
# In another terminal
docker-compose ps

# Should show:
# privacy-cloak-frontend-1   Running   0.0.0.0:3000->3000/tcp
# privacy-cloak-backend-1    Running   0.0.0.0:8000->8000/tcp
```

### Step 3: View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Services

```bash
docker-compose down

# With volume cleanup
docker-compose down -v
```

## Troubleshooting

### Port Already in Use

If port 3000 or 8000 is already in use:

**Option A: Kill existing process**

**Windows:**
```bash
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**macOS/Linux:**
```bash
lsof -ti:3000 | xargs kill -9
```

**Option B: Change ports**

Backend (`backend/.env`):
```env
API_PORT=8001
```

Frontend (`frontend/.env.local`):
```env
NEXT_PUBLIC_API_URL=http://localhost:8001
```

### Module Not Found Error

**Backend:**
```bash
cd backend
pip install --force-reinstall -r requirements.txt
```

**Frontend:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Python Version Conflict

Check your Python version:
```bash
python --version
```

Should be 3.10 or higher. If not:
```bash
python3 --version
python3 -m venv venv
```

### PyTorch Installation Issues

If you encounter CUDA/CPU conflicts:

```bash
# Clean installation
pip uninstall torch torchvision -y
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### Memory Issues

If you get "out of memory":

**Backend (.env):**
- Set `DEVICE=cpu` (uses less RAM than GPU)
- Reduce batch size (if processing multiple images)

**Docker:**
- Increase Docker memory: Docker Desktop → Preferences → Resources → Memory

### Image Processing Issues

Enable debug logging in `backend/.env`:
```env
LOG_LEVEL=DEBUG
```

Check backend logs:
```bash
# Terminal with fastapi running
# Look for detailed error messages
```

### Frontend Blank Page

1. Check browser console (F12 → Console tab)
2. Verify API URL: `console.log(process.env.NEXT_PUBLIC_API_URL)`
3. Check backend is running: Visit http://localhost:8000/docs
4. Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)

## Performance Tuning

### For Better Speed

**GPU Acceleration (Backend):**

1. Install CUDA Toolkit 12.1: https://developer.nvidia.com/cuda-12-1-0-download-archive
2. Install cuDNN: https://developer.nvidia.com/cudnn
3. Update requirements.txt with CUDA PyTorch
4. Set in `.env`: `DEVICE=cuda`

**Expect 3–5x speedup with GPU**

### For Limited Memory

Backend `.env`:
```env
DEVICE=cpu
MAX_IMAGE_SIZE=10485760  # 10MB instead of 20MB
```

## Verification Checklist

- [ ] Backend runs without errors (`http://localhost:8000/docs`)
- [ ] Frontend loads successfully (`http://localhost:3000`)
- [ ] Drag-and-drop upload works
- [ ] Cloaking completes in < 3 seconds
- [ ] Metrics display correctly
- [ ] Download button works
- [ ] Batch processing works
- [ ] Detection analyzer works

## Next Steps

1. Read [DEPLOYMENT.md](DEPLOYMENT.md) for production setup
2. Explore advanced features in code comments
3. Check API documentation at http://localhost:8000/docs
4. Review cloaking algorithm in `backend/cloaking.py`

## Support

For setup issues:
1. Check error message carefully
2. Review relevant troubleshooting section above
3. Search closed GitHub issues
4. Post on GitHub with:
   - OS and version
   - Python/Node version
   - Error message
   - Steps to reproduce
