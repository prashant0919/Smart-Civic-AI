from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class VisionResult:
    label: str
    confidence: float
    severity_label: str
    severity_score: float
    description: str

class VisionAnalyzer:
    _instance = None
    _model = None
    _processor = None
    _device = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VisionAnalyzer, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Lazy load the model to save memory during app startup until needed."""
        if self._model is not None:
            return

        try:
            logger.info("Initializing CLIP Vision Model...")
            # Use MPS for Mac, CUDA for Nvidia, or CPU
            if torch.cuda.is_available():
                self._device = "cuda"
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                self._device = "mps"
            else:
                self._device = "cpu"
                
            model_id = "openai/clip-vit-base-patch32"
            self._model = CLIPModel.from_pretrained(model_id).to(self._device)
            self._processor = CLIPProcessor.from_pretrained(model_id)
            logger.info(f"CLIP Model loaded on {self._device}")
        except Exception as e:
            logger.error(f"Failed to load CLIP model: {e}")
            self._model = None
            self._processor = None

    def analyze_image(self, image_path: Path) -> VisionResult | None:
        """
        Analyzes a civic issue image using zero-shot classification.
        Returns a VisionResult or None if analysis fails.
        """
        if self._model is None:
            self._initialize()
            if self._model is None:
                return None

        try:
            image = Image.open(image_path).convert("RGB")
            
            # 1. Classify the Type of Issue
            issue_labels = [
                "a photograph of a pothole, road damage, or a flooded unpaved dirt road",
                "garbage and trash bags overflowing from a bin",
                "a broken streetlight at night",
                "water flooding from a broken pipe on a street",
                "a traffic jam with many cars",
                "an open manhole or exposed dangerous wires",
                "a clean road or street with no problems"
            ]
            
            # Map prompts back to labels
            label_map = {
                issue_labels[0]: "Road Damage / Pothole",
                issue_labels[1]: "Garbage / Waste Overflow",
                issue_labels[2]: "Streetlight Failure",
                issue_labels[3]: "Water Leakage / Drainage",
                issue_labels[4]: "Traffic Congestion",
                issue_labels[5]: "Public Safety",
                issue_labels[6]: "No Issue Found"
            }

            # 2. Analyze Severity
            severity_labels = [
                "a minor issue, superficial damage, or small inconvenience",
                "a moderate problem that requires maintenance",
                "a severe, dangerous, and large-scale hazard"
            ]

            inputs = self._processor(
                text=issue_labels + severity_labels,
                images=image,
                return_tensors="pt",
                padding=True
            ).to(self._device)

            with torch.no_grad():
                outputs = self._model(**inputs)
                logits = outputs.logits_per_image[0]

            # Extract Issue Prediction
            issue_logits = logits[:len(issue_labels)]
            issue_probs = issue_logits.softmax(dim=-1).cpu().numpy()
            best_issue_idx = issue_probs.argmax()
            raw_label = issue_labels[best_issue_idx]
            final_label = label_map.get(raw_label, "Other Civic Issue")
            issue_confidence = float(issue_probs[best_issue_idx])

            # Extract Severity Prediction
            severity_logits = logits[len(issue_labels):]
            severity_probs = severity_logits.softmax(dim=-1).cpu().numpy()
            best_sev_idx = severity_probs.argmax()
            sev_levels = ["Low", "Medium", "High"]
            final_severity = sev_levels[best_sev_idx]
            severity_score = float(severity_probs[best_sev_idx])

            description = f"Visual analysis identified '{final_label}' with {issue_confidence:.1%} confidence. Severity judged as {final_severity}."

            return VisionResult(
                label=final_label,
                confidence=issue_confidence,
                severity_label=final_severity,
                severity_score=severity_score,
                description=description
            )

        except Exception as e:
            logger.error(f"Error analyzing image {image_path}: {e}")
            return None

# Export a singleton instance
vision_analyzer = VisionAnalyzer()
