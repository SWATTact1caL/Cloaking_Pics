# Privacy Cloak – Image Protection Tool

A sophisticated web application that applies adversarial perturbations to images, protecting user privacy while maintaining visual fidelity for human viewing.

## Features

- **Drag-and-drop image upload** (JPG, PNG, WebP up to 20MB)
- **Intelligent cloaking algorithm** with SSIM ≥ 0.98
- **Pixel-level transformations** that defeat automated analysis
- **Side-by-side comparison** with slider tool
- **Real-time metrics** (PSNR, pixel modifications, faces protected)
- **Batch processing** support
- **Batch mode analysis** to detect cloaking in images
- **Face detection** for selective protection
- **Privacy-first design** – no image storage

## Tech Stack

### Frontend
- **Next.js 14** with React 18
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **React Dropzone** for file uploads
- **OpenCV.js** for client-side image processing

### Backend
- **FastAPI** (Python)
- **PyTorch** for neural networks
- **OpenCV** for image processing
- **NumPy** for array operations
- **Pillow** for image I/O

## Project Structure

```
privacy-cloak/
├── README.md                 # This file
├── SETUP.md                  # Detailed setup instructions
├── DEPLOYMENT.md             # Production deployment guide
├── docker-compose.yml        # Docker setup
├── frontend/                 # Next.js application
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── public/
│   ├── package.json
│   ├── next.config.js
│   └── tailwind.config.js
└── backend/                  # FastAPI server
    ├── main.py               # Entry point
    ├── cloaking.py           # Cloaking algorithm
    ├── detection.py          # Cloak detection engine
    ├── requirements.txt
    └── models/               # Pre-trained models (if any)
```

## Quick Start

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.10+ (for backend)
- Docker & Docker Compose (optional)

### Without Docker

**Backend Setup:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Frontend Setup:**
```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000`

### With Docker

```bash
docker-compose up
```

Then visit `http://localhost:3000`

## Core Functionality

### Cloaking Algorithm

The cloaking engine applies gradient-directed perturbations:
1. Detects faces and texture regions
2. Applies controlled perturbation (epsilon: 0.001–0.005)
3. Maintains SSIM ≥ 0.98
4. Avoids face regions (GDPR-compliant face protection)

### Privacy Dashboard

Shows metrics for each image:
- **PSNR (dB)** – Peak Signal-to-Noise Ratio
- **SSIM** – Structural Similarity Index (target ≥ 0.98)
- **Pixels Modified** – Exact count of modified pixels
- **Faces Protected** – Number of detected faces
- **Perturbation Strength** – Intensity slider (1–100%)

### Batch Processing

Upload multiple images and process sequentially:
- Progress tracking
- Downloadable ZIP of cloaked images
- Preserves original filenames with `_cloaked` suffix

### Cloak Detection

Analyze images to detect if cloaking was applied:
- Noise signature analysis
- Entropy detection
- Verdict: CLOAKED or CLEAN

## API Endpoints

### POST `/api/cloak`
Applies cloaking to a single image.

**Request:**
```json
{
  "image_base64": "...",
  "intensity": 50,
  "protect_faces": true
}
```

**Response:**
```json
{
  "cloaked_image": "...",
  "metrics": {
    "psnr": 42.5,
    "ssim": 0.985,
    "pixels_modified": 125000,
    "faces_protected": 2,
    "perturbation_strength": 0.004
  }
}
```

### POST `/api/batch`
Processes multiple images.

### POST `/api/detect`
Analyzes an image for cloaking signatures.

## Configuration

### Environment Variables (Backend)

Create `.env` in `backend/`:
```env
API_HOST=0.0.0.0
API_PORT=8000
MAX_IMAGE_SIZE=20971520  # 20MB
DEVICE=cpu  # or 'cuda' for GPU
```

### Environment Variables (Frontend)

Create `.env.local` in `frontend/`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Security & Privacy

- ✅ No image storage on server
- ✅ In-memory processing only
- ✅ Automatic cleanup after processing
- ✅ HTTPS recommended for production
- ✅ Face detection respects privacy (local processing)
- ✅ No data collection or logging

## Performance

- **Single image**: 2–3 seconds (CPU)
- **Batch of 10**: ~25 seconds (GPU ~5 seconds)
- **Memory**: ~500MB for frontend + 200MB per image (backend)
- **Image size limit**: 20MB

## Troubleshooting

### Image processing fails
- Check backend logs: `docker logs backend`
- Ensure image format is supported (JPG, PNG, WebP)
- Verify file size < 20MB

### Frontend shows blank
- Check browser console for errors
- Verify API URL in `.env.local`
- Try hard refresh (Ctrl+Shift+R)

### GPU not detected (CUDA)
- Install PyTorch with CUDA: `pip install torch torchvision -f https://download.pytorch.org/whl/cu118/torch_stable.html`
- Set `DEVICE=cuda` in `.env`

## Advanced Features (Future)

- [ ] Adversarial attack testing UI
- [ ] Heatmap visualization of changes
- [ ] Mobile camera upload
- [ ] Public API for developers
- [ ] Browser extension
- [ ] Batch API with webhooks

## License

MIT License – See LICENSE file

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Support

For issues, questions, or suggestions:
- GitHub Issues: [link]
- Email: support@privacycloak.io

---

**Disclaimer:** This tool is for personal privacy protection. Users are responsible for compliance with local laws regarding image modification and distribution.
