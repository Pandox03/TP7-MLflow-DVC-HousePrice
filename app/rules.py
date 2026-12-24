"""Règles métier de HousePrice AI : champs nécessaires à une prédiction."""

REQUIRED_FIELDS = [
    "area_m2",
    "bedrooms",
    "bathrooms",
    "age_years",
    "distance_center_km",
    "neighborhood",
]

# Catégories réellement présentes dans data/raw/house_prices.csv (entraînement atelier 7).
ALLOWED_NEIGHBORHOODS = ("Ain Sebaa", "Centre", "Maarif", "Sidi Maarouf")


def missing_fields(values: dict) -> list[str]:
    """Retourne les champs nécessaires dont la valeur est absente (None)."""
    return [name for name in REQUIRED_FIELDS if values.get(name) is None]
