# Quick Reference Guide

Quick lookup for common tasks and commands.

## Getting Started (< 15 minutes)

### Option 1: Automated Setup

**Windows:**
```batch
double-click setup.bat
```

**Linux/macOS:**
```bash
bash setup.sh
```

### Option 2: Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Frontend** (new terminal):
```bash
cd frontend
npm install
npm run dev
```

**Visit:** http://localhost:3000

### Option 3: Docker

```bash
docker-compose up --build
```

---

## Common Commands

### Backend

| Task | Command |
|------|---------|
| Start server | `cd backend && python main.py` |
| Install deps | `pip install -r requirements.txt` |
| Update deps | `pip install -U -r requirements.txt` |
| API docs | Visit http://localhost:8000/docs |
| Health check | `curl http://localhost:8000/health` |
| Run tests | `pytest tests/` |
| Activate venv | `source venv/bin/activate` |
| Deactivate venv | `deactivate` |

### Frontend

| Task | Command |
|------|---------|
| Dev server | `cd frontend && npm run dev` |
| Build | `npm run build` |
| Start (prod) | `npm start` |
| Install deps | `npm install` |
| Update deps | `npm update` |
| Lint | `npm run lint` |
| Add package | `npm install <package-name>` |

### Docker

| Task | Command |
|------|---------|
| Start | `docker-compose up` |
| Build | `docker-compose up --build` |
| Stop | `docker-compose down` |
| Logs | `docker-compose logs -f` |
| Backend logs | `docker-compose logs -f backend` |
| Frontend logs | `docker-compose logs -f frontend` |

---

## Development Workflow

### 1. Start Backend
```bash
cd backend
source venv/bin/activate
python main.py
# Runs on http://localhost:8000
# API docs: http://localhost:8000/docs
```

### 2. Start Frontend (new terminal)
```bash
cd frontend
npm run dev
# Runs on http://localhost:3000
# Auto-reloads on save
```

### 3. Make Changes
- **Backend**: Edit `backend/*.py` (auto-reloads)
- **Frontend**: Edit `frontend/app/**` or `frontend/components/**` (auto-reloads)

### 4. Test
- Visit http://localhost:3000
- Upload an image
- Check browser console (F12) for errors
- Check backend logs for errors

---

## Debugging

### Backend Debugging

**Enable debug logging:**
```env
# In backend/.env
LOG_LEVEL=DEBUG
```

**Check logs:**
```bash
# Running locally
tail -f backend.log

# Docker
docker-compose logs -f backend
```

**Test API directly:**
```bash
curl -X GET http://localhost:8000/health

curl -X POST http://localhost:8000/api/config
```

### Frontend Debugging

**Browser DevTools (F12):**
- Console: JavaScript errors
- Network: API requests
- Performance: Load times
- Elements: DOM inspection

**React DevTools:**
- Chrome extension: React Developer Tools
- Firefox extension: React Developer Tools

---

## Environment Variables

### Backend (.env)

```env
# Server
API_HOST=0.0.0.0           # Listen address
API_PORT=8000              # Port number
ENVIRONMENT=development    # development|production
LOG_LEVEL=INFO             # DEBUG|INFO|WARNING|ERROR

# Processing
DEVICE=cpu                 # cpu|cuda
MAX_IMAGE_SIZE=20971520    # 20MB
CORS_ORIGINS=http://localhost:3000

# Optional
CLEANUP_INTERVAL=300
RATE_LIMIT=100/hour
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAX_FILE_SIZE=20971520
NEXT_PUBLIC_APP_NAME=Privacy Cloak
NEXT_PUBLIC_ENVIRONMENT=development
```

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Port 3000 already in use | `lsof -ti:3000 \| xargs kill -9` |
| Port 8000 already in use | `lsof -ti:8000 \| xargs kill -9` |
| ModuleNotFoundError | `cd backend && pip install -r requirements.txt` |
| npm ERR! | `cd frontend && rm -rf node_modules && npm install` |
| CORS error | Check `CORS_ORIGINS` in backend/.env |
| API connection failed | Verify backend running at `http://localhost:8000/health` |
| Blank frontend | Check browser console (F12) for errors |
| Image won't process | Check file size < 20MB, format JPG/PNG/WebP |

---

## File Editing Guide

### When to Update

| File | When | How |
|------|------|-----|
| `requirements.txt` | Add Python package | Add `package==version` |
| `package.json` | Add npm package | Use `npm install <package>` |
| `backend/.env` | Change settings | Edit key=value pairs |
| `frontend/.env.local` | Change settings | Edit key=value pairs |

### Backend Code Structure

```python
# backend/main.py - API routes
@app.post("/api/cloak")
async def cloak_image(...):
    """Add doc here"""
    result = apply_cloak(...)
    return JSONResponse(...)

# backend/cloaking.py - Processing
def apply_cloak(image_bytes, ...):
    """Core algorithm"""
    return {...}

# backend/detection.py - Analysis
def detect_cloak(image_bytes):
    """Detection logic"""
    return {...}
```

### Frontend Code Structure

```tsx
// Components always export default
export default function ComponentName() {
  const [state, setState] = useState(null)
  return <div>...</div>
}

// Use Tailwind for styling
className="px-4 py-2 bg-accent-500 rounded-lg"

// Use Framer for animations
<motion.div animate={{opacity: 1}}>...</motion.div>
```

---

## Testing an Image

**Perfect test case:**
- Format: PNG or JPG
- Size: 1-5 MB
- Content: Photo with faces, text, or details
- Resolution: 800x600 or larger

**Quick test link:**
Download from unsplash.com or pixabay.com

---

## Database (Future)

Currently **NO DATABASE** - all processing in-memory.

To add PostgreSQL later:
1. Add service to docker-compose.yml
2. Add `SQLAlchemy` to requirements.txt
3. Create models in new `backend/models.py`
4. Update data operations in `main.py`

---

## Deployment Quick Reference

### Frontend: Vercel

```bash
vercel login
vercel --prod
```

### Backend: Railway

```bash
railway login
railway link
railway up
```

### Both: Docker Hub

```bash
docker build -t username/privacy-cloak-backend:latest ./backend
docker push username/privacy-cloak-backend:latest
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for full instructions.

---

## Useful Resources

- [Next.js Docs](https://nextjs.org/docs)
- [FastAPI Docs](https://fastapi.tiangolo.com)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Framer Motion](https://www.framer.com/motion/)
- [React Hooks](https://react.dev/reference/react)
- [OpenCV Python](https://docs.opencv.org/master/d6/d00/tutorial_py_root.html)

---

## Getting Help

1. **Check logs**: Backend and frontend logs show most errors
2. **Try again**: Many issues solve with restart
3. **Update**: Run `pip install -U` and `npm update`
4. **Clean**: Delete cache and reinstall
5. **Ask**: Post on GitHub issues with full error message

---

## Project Checklist

- [ ] Backend starts without errors
- [ ] Frontend loads at http://localhost:3000
- [ ] Can upload an image
- [ ] Processing completes in < 5 seconds
- [ ] Metrics display correctly
- [ ] Download button works
- [ ] Can detect cloaking
- [ ] No console errors (F12)

---

**Last Updated: 2024**

For detailed guides, see README.md, SETUP.md, or DEPLOYMENT.md
