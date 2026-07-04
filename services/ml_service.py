"""Machine learning service - Random Forest placement prediction."""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from config import Config
from utils.db import execute_query

FEATURE_COLUMNS = [
    "cgpa", "tenth_percentage", "twelfth_percentage", "semester_gpa",
    "backlogs", "programming_score", "technical_skill_score",
    "communication_score", "aptitude_score", "logical_reasoning",
    "projects", "internships", "certifications", "hackathons",
    "leadership_score", "attendance", "resume_score",
]

COLUMN_MAP = {
    "student id": "student_id",
    "department": "department",
    "cgpa": "cgpa",
    "10th percentage": "tenth_percentage",
    "12th percentage": "twelfth_percentage",
    "semester gpa": "semester_gpa",
    "backlogs": "backlogs",
    "programming score": "programming_score",
    "technical skill score": "technical_skill_score",
    "communication score": "communication_score",
    "aptitude score": "aptitude_score",
    "logical reasoning": "logical_reasoning",
    "projects": "projects",
    "internships": "internships",
    "certifications": "certifications",
    "hackathons": "hackathons",
    "leadership score": "leadership_score",
    "attendance": "attendance",
    "resume score": "resume_score",
    "placement status": "placement_status",
    "expected salary": "expected_salary",
    "company type": "company_type",
}


def normalize_columns(df):
    df.columns = [str(c).strip().lower() for c in df.columns]
    rename = {c: COLUMN_MAP[c] for c in df.columns if c in COLUMN_MAP}
    return df.rename(columns=rename)


def clean_dataframe(df):
    df = normalize_columns(df.copy())
    for col in FEATURE_COLUMNS + ["placement_status"]:
        if col not in df.columns:
            if col == "placement_status":
                df[col] = 0
            else:
                df[col] = 0
    numeric_cols = FEATURE_COLUMNS + ["placement_status", "expected_salary"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in FEATURE_COLUMNS:
        median = df[col].median() if not df[col].isna().all() else 0
        df[col] = df[col].fillna(median)
    if "placement_status" in df.columns:
        df["placement_status"] = df["placement_status"].fillna(0).astype(int)
        df["placement_status"] = df["placement_status"].apply(lambda x: 1 if x in (1, "1", "placed", "Placed", "yes", "Yes") else 0)
    df["skill_avg"] = df[[
        "programming_score", "technical_skill_score", "communication_score",
        "aptitude_score", "logical_reasoning",
    ]].mean(axis=1)
    df["experience_score"] = (
        df["projects"] * 2 + df["internships"] * 3 +
        df["certifications"] + df["hackathons"]
    )
    df["academic_score"] = (df["cgpa"] * 10 + df["semester_gpa"] * 5) / 2
    return df


def load_dataset_from_db():
    rows = execute_query("SELECT * FROM placement_dataset", fetch_all=True) or []
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows)


def train_model():
    df = load_dataset_from_db()
    if df.empty or len(df) < 10:
        return {"success": False, "message": "Need at least 10 records in dataset to train model."}

    df = clean_dataframe(df)
    extra_features = ["skill_avg", "experience_score", "academic_score"]
    all_features = FEATURE_COLUMNS + extra_features

    X = df[all_features]
    y = df["placement_status"]

    if y.nunique() < 2:
        return {"success": False, "message": "Dataset must contain both placed and not-placed students."}

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=12)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    accuracy = round(accuracy_score(y_test, y_pred) * 100, 2)
    cm = confusion_matrix(y_test, y_pred).tolist()
    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    bundle = {
        "model": model,
        "features": all_features,
        "accuracy": accuracy,
        "confusion_matrix": cm,
        "classification_report": report,
    }
    joblib.dump(bundle, Config.MODEL_PATH)

    return {
        "success": True,
        "accuracy": accuracy,
        "confusion_matrix": cm,
        "classification_report": report,
        "train_size": len(X_train),
        "test_size": len(X_test),
    }


def get_model_accuracy():
    if not os.path.exists(Config.MODEL_PATH):
        return 0
    try:
        bundle = joblib.load(Config.MODEL_PATH)
        return bundle.get("accuracy", 0)
    except Exception:
        return 0


def extract_features_from_profile(profile):
    def val(key, default=0):
        v = profile.get(key)
        try:
            return float(v) if v not in (None, "") else default
        except (TypeError, ValueError):
            return default

    def count_items(text):
        if not text:
            return 0
        parts = [p.strip() for p in str(text).replace(",", "\n").split("\n") if p.strip()]
        return len(parts)

    features = {
        "cgpa": val("cgpa"),
        "tenth_percentage": val("tenth_percentage"),
        "twelfth_percentage": val("twelfth_percentage"),
        "semester_gpa": val("semester_gpa", val("cgpa")),
        "backlogs": val("backlogs"),
        "programming_score": val("programming_score") or min(100, val("cgpa") * 10),
        "technical_skill_score": val("technical_skill_score") or min(100, count_items(profile.get("technical_skills")) * 15),
        "communication_score": val("communication_score") or 50,
        "aptitude_score": val("aptitude_score") or 50,
        "logical_reasoning": val("logical_reasoning") or 50,
        "projects": count_items(profile.get("projects")),
        "internships": count_items(profile.get("internships")),
        "certifications": count_items(profile.get("certifications")),
        "hackathons": count_items(profile.get("hackathons")),
        "leadership_score": val("leadership_score") or 50,
        "attendance": val("attendance") or 85,
        "resume_score": val("resume_score") or 60,
    }
    features["skill_avg"] = np.mean([
        features["programming_score"], features["technical_skill_score"],
        features["communication_score"], features["aptitude_score"],
        features["logical_reasoning"],
    ])
    features["experience_score"] = (
        features["projects"] * 2 + features["internships"] * 3 +
        features["certifications"] + features["hackathons"]
    )
    features["academic_score"] = (features["cgpa"] * 10 + features["semester_gpa"] * 5) / 2
    return features


def predict_with_model(profile):
    if not os.path.exists(Config.MODEL_PATH):
        return None
    try:
        bundle = joblib.load(Config.MODEL_PATH)
        model = bundle["model"]
        feature_names = bundle["features"]
        features = extract_features_from_profile(profile)
        vector = [features[f] for f in feature_names]
        proba = model.predict_proba([vector])[0]
        classes = list(model.classes_)
        placed_idx = classes.index(1) if 1 in classes else 0
        placement_prob = proba[placed_idx] * 100
        confidence = max(proba) * 100
        predicted = model.predict([vector])[0]
        return {
            "placement_probability": round(placement_prob, 1),
            "confidence": round(confidence, 1),
            "status": "Placed" if predicted == 1 else "Not Placed",
            "model_accuracy": bundle.get("accuracy", 0),
            "expected_salary": estimate_salary(features, placement_prob),
        }
    except Exception as exc:
        print("ML prediction error:", exc)
        return None


def estimate_salary(features, placement_prob):
    base = 3.5
    base += (features["cgpa"] - 6) * 0.8
    base += features["programming_score"] / 30
    base += features["internships"] * 0.5
    base += (placement_prob / 100) * 5
    return round(max(3.0, min(base, 25.0)), 1)
