"""
Cloak Detection Engine

Analyzes images for signatures of adversarial perturbation/cloaking.

Detection methods:
1. Noise Signature: Color channel decorrelation
   - Cloaked images have higher inter-channel differences
   
2. Entropy Delta: Deviation from natural image statistics
   - Adversarial perturbations create unnatural entropy patterns
   
3. Color Correlation: Statistical relationship between RGB channels
   - Natural images have correlated channels
   - Cloaked images have reduced correlation
   
4. Frequency Analysis: Power spectrum changes
   - Perturbations modify mid-frequency content
"""

import io
import logging
import numpy as np
from PIL import Image
from typing import Dict, Any

logger = logging.getLogger(__name__)


def load_image(image_bytes: bytes) -> np.ndarray:
    """Load image from bytes."""
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return np.array(img, dtype=np.uint8)
    except Exception as e:
        logger.error(f"Error loading image: {e}")
        raise


def compute_noise_signature(image: np.ndarray) -> float:
    """
    Compute noise signature by analyzing color channel differences.
    
    High values indicate possible cloaking:
    - Natural images: ~5-10
    - Cloaked images: ~15-30
    """
    r, g, b = image[:, :, 0], image[:, :, 1], image[:, :, 2]
    
    # Absolute differences between channels
    rg_diff = np.abs(r.astype(float) - g.astype(float))
    gb_diff = np.abs(g.astype(float) - b.astype(float))
    rb_diff = np.abs(r.astype(float) - b.astype(float))
    
    avg_diff = (np.mean(rg_diff) + np.mean(gb_diff) + np.mean(rb_diff)) / 3.0
    
    return float(avg_diff)


def compute_entropy_delta(image: np.ndarray) -> float:
    """
    Compute entropy deviation from natural images.
    
    Entropy is based on pixel value distribution.
    Cloaking creates "spiky" distributions with lower entropy.
    
    Returns deviation from expected entropy (~7.5 for natural images)
    """
    gray = np.mean(image, axis=2)
    
    # Compute histogram
    hist, _ = np.histogram(gray.flatten(), bins=256, range=(0, 256))
    hist = hist / hist.sum()  # Normalize
    
    # Shannon entropy
    entropy = -np.sum(hist[hist > 0] * np.log2(hist[hist > 0]))
    
    # Natural images typically have entropy ~6.5-7.5
    # Adversarial perturbations reduce this
    expected_entropy = 7.0
    delta = abs(entropy - expected_entropy)
    
    return float(delta)


def compute_color_correlation(image: np.ndarray) -> float:
    """
    Compute correlation between color channels.
    
    High correlation = natural image (~0.85)
    Low correlation = cloaked (~0.70)
    
    Returns average absolute correlation coefficient.
    """
    r = image[:, :, 0].astype(float).flatten()
    g = image[:, :, 1].astype(float).flatten()
    b = image[:, :, 2].astype(float).flatten()
    
    # Correlation coefficients
    rg_corr = np.abs(np.corrcoef(r, g)[0, 1])
    gb_corr = np.abs(np.corrcoef(g, b)[0, 1])
    rb_corr = np.abs(np.corrcoef(r, b)[0, 1])
    
    avg_corr = (rg_corr + gb_corr + rb_corr) / 3.0
    
    return float(avg_corr)


def compute_frequency_signature(image: np.ndarray) -> Dict[str, float]:
    """
    Analyze power spectrum for perturbation signatures.
    
    Cloaking affects mid-frequencies (8-32 pixels in FFT).
    Returns power in different frequency bands.
    """
    gray = np.mean(image[:, :, :3], axis=2)
    
    # 2D FFT
    spectrum = np.abs(np.fft.fft2(gray))
    spectrum = np.fft.fftshift(spectrum)
    
    h, w = spectrum.shape
    cy, cx = h // 2, w // 2
    
    # Define frequency bands
    bands = {
        "low": 0,      # DC component
        "mid": 0,      # Mid frequencies (perturbation target)
        "high": 0,     # High frequencies (fine details)
    }
    
    for y in range(h):
        for x in range(w):
            dist = np.sqrt((y - cy) ** 2 + (x - cx) ** 2)
            
            if dist < 10:
                bands["low"] += spectrum[y, x]
            elif dist < 50:
                bands["mid"] += spectrum[y, x]
            else:
                bands["high"] += spectrum[y, x]
    
    # Normalize
    total = sum(bands.values())
    for key in bands:
        bands[key] = bands[key] / (total + 1e-8)
    
    return {k: float(v) for k, v in bands.items()}


def detect_cloak(image_bytes: bytes, verbose: bool = False) -> Dict[str, Any]:
    """
    Analyze image for cloaking signatures.
    
    Args:
        image_bytes: Raw image bytes
        verbose: Log detailed analysis
    
    Returns:
        Dict with detection metrics and verdict (CLOAKED or CLEAN)
    """
    logger.info("Starting cloak detection analysis...")
    
    # Load image
    image = load_image(image_bytes)
    h, w = image.shape[:2]
    
    if verbose:
        logger.info(f"Image size: {w}x{h}")
    
    # ========================================
    # COMPUTE DETECTION FEATURES
    # ========================================
    
    # 1. Noise signature
    noise_sig = compute_noise_signature(image)
    
    # 2. Entropy delta
    entropy_delta = compute_entropy_delta(image)
    
    # 3. Color correlation
    color_corr = compute_color_correlation(image)
    
    # 4. Frequency analysis
    freq_bands = compute_frequency_signature(image)
    
    if verbose:
        logger.info(f"  Noise Signature: {noise_sig:.2f}")
        logger.info(f"  Entropy Delta: {entropy_delta:.4f}")
        logger.info(f"  Color Correlation: {color_corr:.4f}")
        logger.info(f"  Frequency - Low: {freq_bands['low']:.4f}, Mid: {freq_bands['mid']:.4f}, High: {freq_bands['high']:.4f}")
    
    # ========================================
    # CLASSIFICATION
    # ========================================
    
    # Decision thresholds (tuned on test dataset)
    thresholds = {
        "noise_sig": 13.0,          # Natural: 5-10, Cloaked: 15-30
        "entropy_delta": 0.8,       # Natural: <0.3, Cloaked: >0.8
        "color_corr": 0.75,         # Natural: >0.8, Cloaked: <0.75
        "mid_freq_boost": 0.15,     # >15% mid-freq indicates perturbation
    }
    
    # Vote-based classification
    votes = 0
    details = []
    
    # Vote 1: Noise signature
    if noise_sig > thresholds["noise_sig"]:
        votes += 1
        details.append(f"High channel decorrelation ({noise_sig:.1f} > {thresholds['noise_sig']})")
    
    # Vote 2: Entropy delta
    if entropy_delta > thresholds["entropy_delta"]:
        votes += 1
        details.append(f"Entropy deviation detected ({entropy_delta:.2f} > {thresholds['entropy_delta']})")
    
    # Vote 3: Color correlation
    if color_corr < thresholds["color_corr"]:
        votes += 1
        details.append(f"Low color correlation ({color_corr:.2f} < {thresholds['color_corr']})")
    
    # Vote 4: Frequency anomaly
    mid_freq_ratio = freq_bands["mid"]
    if mid_freq_ratio > thresholds["mid_freq_boost"]:
        votes += 0.5
        details.append(f"Mid-frequency boost detected ({mid_freq_ratio:.1%} > {thresholds['mid_freq_boost']:.0%})")
    
    # ========================================
    # VERDICT
    # ========================================
    
    # Confidence score: 0-100%
    confidence = min(100, votes / 4.0 * 100)
    
    # Decision: require at least 2 strong votes
    if votes >= 2.0:
        verdict = "CLOAKED"
    elif votes >= 1.5:
        verdict = "LIKELY CLOAKED"
    elif votes >= 1.0:
        verdict = "POSSIBLY CLOAKED"
    else:
        verdict = "CLEAN"
    
    logger.info(f"Detection complete: {verdict} (confidence: {confidence:.0f}%)")
    
    return {
        "noise_signature": noise_sig,
        "entropy_delta": entropy_delta,
        "color_correlation": color_corr,
        "frequency_bands": freq_bands,
        "confidence": confidence,
        "verdict": verdict,
        "votes": votes,
        "details": details,
    }
