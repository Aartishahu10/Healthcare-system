from pathlib import Path
import numpy as np

try:
    from PIL import Image
except ImportError:
    Image = None

DISCLAIMER = ("Preliminary decision support only. This is not a confirmed veterinary diagnosis. "
              "Consult a licensed veterinarian for symptoms, emergencies, or treatment decisions.")

SYMPTOM_RISK = {
    "vomiting": {"Gastrointestinal irritation": 0.42, "Dietary indiscretion": 0.31},
    "diarrhea": {"Gastrointestinal infection": 0.45, "Dietary indiscretion": 0.28},
    "lethargy": {"Systemic illness": 0.38, "Infection": 0.28},
    "coughing": {"Respiratory infection": 0.46, "Kennel cough": 0.32},
    "itching": {"Skin allergy": 0.48, "Parasite irritation": 0.35},
    "limping": {"Musculoskeletal injury": 0.46, "Joint inflammation": 0.30},
}


def assess_symptoms(symptoms):
    tokens = {s.strip().lower() for s in symptoms if s.strip()}
    scores = {}
    for token in tokens:
        for condition, score in SYMPTOM_RISK.get(token, {}).items():
            scores[condition] = max(scores.get(condition, 0), score)
    if not scores:
        return {"risk_assessment": [], "limitations": ["No supported symptom match found."]}
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return {
        "risk_assessment": [{"condition": c, "confidence": round(s, 3)} for c, s in ranked],
        "limitations": ["Rule-based assessment; does not replace veterinary examination."]
    }


def validate_image(stream, mime_type):
    if mime_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise ValueError("Only JPEG, PNG and WebP images are accepted")
    if Image is None:
        raise ValueError("Image processing dependency is unavailable")
    try:
        image = Image.open(stream)
        image.verify()
        stream.seek(0)
        image = Image.open(stream).convert("RGB")
        image.thumbnail((1024, 1024))
        return np.asarray(image)
    except Exception as exc:
        raise ValueError("Invalid or corrupted image") from exc


def skin_image_assessment(array):
    model_path = Path(__file__).resolve().parents[2] / "models" / "skin_cnn.keras"
    class_path = model_path.parent / "class_names.txt"
    if model_path.exists() and class_path.exists():
        try:
            import tensorflow as tf
            model = tf.keras.models.load_model(model_path)
            image = tf.image.resize(array, (224, 224)) / 255.0
            probabilities = model.predict(image[tf.newaxis, ...], verbose=0)[0]
            classes = class_path.read_text().splitlines()
            index = int(probabilities.argmax())
            return {
                "condition": classes[index],
                "confidence": round(float(probabilities[index]), 3),
                "explanation": "CNN prediction from the configured checkpoint.",
                "limitations": ["Requires a licensed veterinarian to verify the finding."]
            }
        except (ImportError, OSError, ValueError) as exc:
            return {
                "condition": "Model unavailable",
                "confidence": 0.0,
                "explanation": "Configured checkpoint could not be loaded.",
                "limitations": [str(exc)]
            }

    # Deterministic baseline until a documented, evaluated CNN checkpoint is supplied.
    mean = float(np.asarray(array).mean())
    condition = "Image quality review recommended"
    confidence = 0.50
    if mean < 80:
        condition = "Dark image - repeat under bright, even lighting"
    elif mean > 210:
        condition = "Overexposed image - repeat under softer lighting"
    return {
        "condition": condition,
        "confidence": confidence,
        "explanation": "Baseline image-quality assessment only; no disease classifier checkpoint loaded.",
        "limitations": ["No trained CNN checkpoint configured.", "Not a diagnosis."]
    }

