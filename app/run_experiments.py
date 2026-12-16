"""Expérimentations Atelier 8 : formulations, manques, température, prédiction."""

from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import pandas as pd

from app.nlp import extract_features, extract_raw_features
from app.schemas import HouseFeatures

REQUIRED_FIELDS = [
    "area_m2",
    "bedrooms",
    "bathrooms",
    "age_years",
    "distance_center_km",
    "neighborhood",
]

MSG_A = (
    "Maison à Maarif, 120 m², 3 chambres, 2 salles de bain, 10 ans, à 5,5 km du centre."
)
MSG_B = (
    "Je souhaite acheter à Maarif une maison de 120 mètres carrés, comprenant "
    "trois chambres et deux salles de bain. Elle a dix ans et se situe à cinq "
    "kilomètres et demi du centre."
)
MSG_INCOMPLETE_1 = "Je cherche un appartement de 90 m² avec deux chambres à Casablanca."
MSG_INCOMPLETE_2 = "Je cherche une grande maison familiale dans un quartier calme."
MSG_FULL = (
    "Maison à Maarif de 120 m2, 3 chambres, 2 salles de bain, 10 ans, à 5.5 km du centre."
)


def timed_extract(message: str, temperature: float = 0):
    start = time.perf_counter()
    raw = extract_raw_features(message, temperature=temperature)
    elapsed = time.perf_counter() - start
    features = HouseFeatures.model_validate_json(raw)
    return raw, features.model_dump(), round(elapsed, 2)


def predict_if_complete(values: dict):
    missing = [name for name in REQUIRED_FIELDS if values.get(name) is None]
    if missing:
        return None, missing
    model = joblib.load("models/model.joblib")
    X = pd.DataFrame([values], columns=REQUIRED_FIELDS)
    return float(model.predict(X)[0]), []


def main():
    results = {}

    print("=== Exercice 1 : formulations ===")
    raw_a, vals_a, t_a = timed_extract(MSG_A)
    raw_b, vals_b, t_b = timed_extract(MSG_B)
    results["exercice1"] = {
        "A": {"message": MSG_A, "json": vals_a, "raw": raw_a, "temps_s": t_a},
        "B": {"message": MSG_B, "json": vals_b, "raw": raw_b, "temps_s": t_b},
        "identiques": vals_a == vals_b,
    }
    print("A:", vals_a, t_a, "s")
    print("B:", vals_b, t_b, "s")

    print("\n=== Exercice 2 : manquantes ===")
    for label, msg in (("inc1", MSG_INCOMPLETE_1), ("inc2", MSG_INCOMPLETE_2)):
        raw, vals, elapsed = timed_extract(msg)
        price, missing = predict_if_complete(vals)
        results[label] = {
            "message": msg,
            "json": vals,
            "missing": missing,
            "prediction": price,
            "temps_s": elapsed,
        }
        print(label, vals, "missing=", missing)

    print("\n=== Exercice 4 : température ===")
    temp_rows = []
    for i, temp in enumerate([0, 0, 1, 1, 1], start=1):
        raw, vals, elapsed = timed_extract(MSG_FULL, temperature=temp)
        temp_rows.append(
            {
                "essai": i,
                "temperature": temp,
                "json": vals,
                "temps_s": elapsed,
                "raw": raw,
            }
        )
        print(f"essai {i} T={temp}: {vals} ({elapsed}s)")
    first = temp_rows[0]["json"]
    for row in temp_rows:
        row["identique_au_1"] = row["json"] == first
    results["temperature"] = temp_rows

    print("\n=== Prédiction complète ===")
    raw, vals, elapsed = timed_extract(MSG_FULL)
    price, missing = predict_if_complete(vals)
    results["prediction"] = {
        "message": MSG_FULL,
        "json": vals,
        "missing": missing,
        "prix_mad": price,
        "temps_s": elapsed,
    }
    print(vals)
    print("Prix estimé:", None if price is None else f"{price:,.2f} MAD")

    out = Path("atelier8_results.json")
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nRésultats enregistrés dans", out)


if __name__ == "__main__":
    main()
