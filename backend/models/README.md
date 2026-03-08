# Pre-trained Models Directory

This directory is reserved for storing pre-trained neural network models.

## Current Usage

Currently, the Privacy Cloak application doesn't require pre-trained models. The cloaking algorithm uses:
- Computer vision techniques (Sobel filters, DCT)
- NumPy/SciPy for numerical operations
- No neural network models

## Future Models

Models may be added in the future for:
- More accurate face detection (face-recognition models)
- Adversarial attack detection
- Image quality assessment
- Advanced privacy metrics

## Model Storage Guidelines

When adding models:

1. **Keep models out of git** - Add to .gitignore
2. **Download at runtime** - Fetch from external source if needed
3. **Document source** - Include comments about model origin
4. **License check** - Verify model license compatibility (MIT project)
5. **Size considerations** - Large models should be lazy-loaded

## Example: Adding a Custom Model

```python
# backend/main.py

import os
from pathlib import Path

MODEL_DIR = Path(__file__).parent / "models"

def load_custom_model():
    model_path = MODEL_DIR / "model.pth"
    
    # Download if not present
    if not model_path.exists():
        download_model(model_path)
    
    # Load model
    return load_model(model_path)
```

---

This directory may remain empty in standard deployments.
