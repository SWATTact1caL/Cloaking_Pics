# Project Structure Guide

Complete overview of the Privacy Cloak project directory structure and file organization.

```
privacy-cloak/
│
├── README.md                    # Main project documentation
├── SETUP.md                     # Detailed setup instructions
├── DEPLOYMENT.md                # Production deployment guide
├── LICENSE                      # MIT License
├── .gitignore                   # Git ignore file
│
├── setup.sh                     # Quick setup script (Linux/macOS)
├── setup.bat                    # Quick setup script (Windows)
│
├── docker-compose.yml           # Docker orchestration
│
│
├── backend/                     # FastAPI Backend Server
│   ├── main.py                  # FastAPI application entry point
│   ├── cloaking.py              # Cloaking algorithm implementation
│   ├── detection.py             # Cloak detection engine
│   ├── requirements.txt          # Python dependencies
│   ├── Dockerfile               # Docker image for backend
│   ├── .env.example             # Environment variables template
│   ├── .env                     # (created at runtime)
│   │
│   └── models/                  # Pre-trained models (optional)
│       └── (future additions)
│
│
└── frontend/                    # Next.js Frontend Application
    ├── app/                     # Next.js 14 app directory
    │   ├── layout.tsx           # Root layout component
    │   ├── page.tsx             # Home page
    │   └── globals.css          # Global styles (Tailwind)
    │
    ├── components/              # React components
    │   ├── Header.tsx           # Header with title
    │   ├── TabNav.tsx           # Tab navigation
    │   ├── CloakPanel.tsx       # Main cloak UI
    │   ├── DetectPanel.tsx      # Detection UI
    │   ├── ImagePreview.tsx     # Image display
    │   ├── MetricsDisplay.tsx   # Results metrics
    │   └── IntensitySlider.tsx  # Intensity control
    │
    ├── lib/                     # Utility functions
    │   └── api.ts               # API client
    │
    ├── public/                  # Static assets
    │   └── (images, icons, etc.)
    │
    ├── package.json             # npm dependencies & scripts
    ├── package-lock.json        # Dependency lock file
    ├── tsconfig.json            # TypeScript configuration
    ├── next.config.js           # Next.js configuration
    ├── tailwind.config.js       # Tailwind CSS configuration
    ├── postcss.config.js        # PostCSS configuration
    ├── .eslintrc.json           # ESLint configuration
    ├── Dockerfile               # Docker image for frontend
    ├── .env.example             # Environment variables template
    └── .env.local               # (created at runtime)
```

## Directory Descriptions

### Root Level

| File/Folder | Purpose |
|-------------|---------|
| `README.md` | Project overview, features, quick start |
| `SETUP.md` | Detailed installation & troubleshooting |
| `DEPLOYMENT.md` | Production deployment instructions |
| `setup.sh` / `setup.bat` | Automated setup script (platform-specific) |
| `docker-compose.yml` | Multi-container Docker orchestration |
| `backend/` | Python FastAPI backend service |
| `frontend/` | Next.js React frontend application |

### Backend (`/backend`)

```
backend/
├── main.py              Entry point, FastAPI configuration, API routes
├── cloaking.py          Core cloaking algorithm
├── detection.py         Image analysis & cloak detection
├── requirements.txt     Python package dependencies
├── Dockerfile          Container image definition
├── .env.example        Template for environment variables
└── models/             (Optional) Pre-trained AI models
```

**Key Backend Files:**

- **main.py**: FastAPI application with endpoints:
  - `POST /api/cloak` - Apply cloaking to image
  - `POST /api/batch` - Batch processing
  - `POST /api/detect` - Analyze for cloaking
  - `GET /health` - Health check

- **cloaking.py**: Adversarial perturbation algorithm
  - Face detection
  - Gradient-directed noise
  - DCT band targeting
  - Quality metrics (PSNR, SSIM)

- **detection.py**: Reverse analysis to detect cloaking
  - Noise signature analysis
  - Entropy detection
  - Color correlation analysis
  - Frequency domain analysis

### Frontend (`/frontend`)

```
frontend/
├── app/                 Next.js 14 app router directory
│   ├── layout.tsx      Root layout & metadata
│   ├── page.tsx        Home page entry
│   └── globals.css     Tailwind & global styles
├── components/         Reusable React components
├── lib/                Utilities
├── public/             Static assets
├── package.json        npm dependencies & scripts
├── tsconfig.json       TypeScript settings
├── tailwind.config.js  Tailwind CSS configuration
└── Dockerfile          Multi-stage build
```

**Key Frontend Components:**

- **Header.tsx**: Title and subtitle
- **TabNav.tsx**: Tab switching (Cloak/Detect)
- **CloakPanel.tsx**: Main image upload & processing
- **DetectPanel.tsx**: Analysis interface
- **ImagePreview.tsx**: Image display component
- **MetricsDisplay.tsx**: Metrics visualization
- **IntensitySlider.tsx**: Parameter control

**Utilities:**

- **lib/api.ts**: Axios-based API client
  - `cloak_image()` - Backend communication
  - `detect_cloak()` - Detection requests
  - Error handling & data conversion

## Data Flow

```
User Interface (frontend/components/***)
         ↓
API Client (frontend/lib/api.ts)
         ↓
FastAPI Server (backend/main.py)
         ↓
Processing (backend/cloaking.py or detection.py)
         ↓
Response → Metrics Display (frontend/components/MetricsDisplay.tsx)
```

## Development Workflow

1. **Frontend Dev**: 
   - `cd frontend && npm run dev`
   - Changes auto-reload on save

2. **Backend Dev**:
   - `cd backend && python main.py`
   - API docs at `http://localhost:8000/docs`

3. **Full Stack**:
   - `docker-compose up --build`
   - Orchestrates both services

## Configuration Files

### Environment Variables

**Backend (`.env`):**
```env
API_HOST=0.0.0.0
API_PORT=8000
DEVICE=cpu
LOG_LEVEL=INFO
MAX_IMAGE_SIZE=20971520
CORS_ORIGINS=http://localhost:3000
```

**Frontend (`.env.local`):**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAX_FILE_SIZE=20971520
```

### Configuration Files

| File | Purpose |
|------|---------|
| `next.config.js` | Next.js build & runtime config |
| `tailwind.config.js` | Tailwind CSS theming |
| `tsconfig.json` | TypeScript compiler settings |
| `.eslintrc.json` | Code linting rules |
| `postcss.config.js` | CSS processing plugins |

## Build Output Directories

After building/running:

```
backend/
├── __pycache__/        Python cache (ignored)
└── venv/               Virtual environment (ignored)

frontend/
├── node_modules/       npm packages (ignored)
├── .next/              Build output (ignored)
└── out/                Static export (optional)
```

These are automatically excluded via `.gitignore`.

## Key Technologies

### Backend
- **FastAPI**: Modern async web framework
- **PyTorch**: Deep learning (optional GPU support)
- **OpenCV**: Image processing
- **NumPy/SciPy**: Numerical computing
- **Pillow**: Image I/O

### Frontend
- **Next.js 14**: React framework with SSR
- **React 18**: UI library
- **Tailwind CSS**: Utility-first styling
- **Framer Motion**: Animations
- **React Dropzone**: File upload
- **Axios**: HTTP client

## Adding New Features

### Add Backend Endpoint
1. Create function in `main.py`
2. Decorate with `@app.post()` or `@app.get()`
3. Update frontend API client in `lib/api.ts`

### Add Frontend Component
1. Create file in `components/`
2. Export React component
3. Import and use in `app/page.tsx` or parent component

### Add Backend Algorithm
1. Create new file in `backend/`
2. Import into `main.py`
3. Call from route handler

## Testing

### Backend (Future)
```bash
cd backend
pytest tests/
```

### Frontend (Future)
```bash
cd frontend
npm run test
```

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- Vercel (frontend)
- Railway/Heroku (backend)
- Docker containerization
- Google Cloud, AWS options

---

**For questions about this structure, see [SETUP.md](SETUP.md) or [README.md](README.md)**
