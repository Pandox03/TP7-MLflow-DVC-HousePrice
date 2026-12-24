# Compte rendu — Atelier 9 | HousePrice_AI CI/CD

**Nom :** Imad Guidouh  
**Date :** 24/12/2026  
**Dépôt :** https://github.com/Pandox03/TP7-MLflow-DVC-HousePrice

## Objectif

Fiabiliser HousePrice_AI : tests Pytest avec un faux LLM, mesure du vrai Qwen, règle métier sur les quartiers, API FastAPI, image Docker et intégration continue GitHub Actions.

---

## Étape 1 — Tests sans Ollama

Les tests remplacent `extract_raw_features` par une réponse préparée (`faux_llm`). Aucun appel à Ollama.

Test ajouté : une `distance_center_km` négative est refusée par Pydantic.

```text
tests/test_extraction.py::test_distance_negative_refusee PASSED
...
======================== 17 passed, 1 warning in 0.16s ========================
```

Capture : `captures_atelier9/pytest.txt`

### Questions
- **Pourquoi un faux LLM ?** Tests rapides, répétables, indépendants d’Ollama.
- **Que ne mesure-t-on pas ?** La qualité réelle d’extraction de Qwen (compréhension de la phrase).
- **PASSED vs SKIPPED :** PASSED = comportement vérifié ; SKIPPED = test non exécuté.

---

## Étape 2 — Évaluation du vrai LLM

Commande : `python -m app.evaluate`

| Indicateur | Valeur |
|---|---|
| valid_rate | **0.875** |
| field_accuracy | **0.812** |
| avg_seconds | **5.21** |

Fichier : `metrics/eval.json`  
Détail : `captures_atelier9/evaluate.txt` et `captures_atelier9/evaluate_detail.json`

### Erreur d’extraction

**Phrase :** « Un 3 pièces de 95 m² à Ain Sebaa, 2 chambres, 1 salle de bain, 15 ans, à 9 km du centre. »  
**Attendu :** `bedrooms = 2`  
**Extrait :** `bedrooms = 3`  

Le modèle a confondu « 3 pièces » (type de logement) avec le nombre de chambres.

Autre limite : « Je cherche une grande maison familiale dans un quartier calme. » → le LLM a inventé `neighborhood = "un quartier calme"` au lieu de `null`. Pydantic rejette alors la réponse (`valid_rate` baisse).

### Questions
- **Phrase la moins bonne :** la description trop vague (« grande maison familiale… ») est **INVALIDE** ; ensuite « 3 pièces / Ain Sebaa » (1 champ faux) et « Villa neuve (0 an) » (`age_years` manqué).
- **Pourquoi séparer des tests unitaires ?** Les tests vérifient le code ; l’évaluation mesure le vrai LLM, plus lent et variable.
- **Si le LLM invente un quartier :** la prédiction utiliserait une catégorie absente ou incorrecte ; ici la règle métier refuse la valeur.

---

## Étape 3 — Règle métier (rouge → vert)

Quartiers réellement présents dans `data/raw/house_prices.csv` :

`Ain Sebaa`, `Centre`, `Maarif`, `Sidi Maarouf`

Avant correction, `test_quartier_inconnu_refuse` échouait : « Casablanca » était accepté (chaîne valide).  
Après ajout du validateur dans `app/schemas.py` : le test passe.

Capture rouge : `captures_atelier9/pytest_avant_quartier.txt`

### Questions
- **Pourquoi un test ?** Il décrit le comportement attendu et détecte une régression.
- **Pourquoi refuser une chaîne valide ?** Le type `str` ne suffit pas : le quartier doit appartenir aux catégories vues à l’entraînement.

---

## Étape 4 — API et Docker

API locale :

```text
GET  /health   → {"status":"ok","model_loaded":true}
POST /estimate → price_mad = 1678769.43
```

Captures : `captures_atelier9/api_health.txt`, `captures_atelier9/api_estimate.txt`

Docker :

```text
docker build -t housepriceai:1.0 .
docker run -d --name hp -p 8000:8000 -v <projet>/models:/app/models housepriceai:1.0
```

Dans le conteneur, `/health` répond `ok` et `/estimate` donne le même prix.  
Ollama est joint via `OLLAMA_URL=http://host.docker.internal:11434/api/chat`.

Captures : `captures_atelier9/docker_health.txt`, `captures_atelier9/docker_estimate.txt`

Note : l’image et la CI utilisent Python 3.12 et `scikit-learn==1.10.0`, pour charger `models/model.joblib` (entraîné avec 1.10.0).

### Questions
- **/health :** smoke test : le service démarre et indique si le modèle est chargé.
- **Image vs conteneur :** l’image est le modèle figé ; le conteneur est une exécution de cette image.
- **Ollama et Docker :** `localhost` désigne le conteneur, pas le PC hôte ; il faut une autre adresse (`host.docker.internal`).

---

## Étape 5 — GitHub Actions

Workflow : `.github/workflows/ci.yml`

Déclencheurs : `push` sur `main` et `pull_request`.

Étapes :
1. `qualite-et-tests` : install, `ruff check app tests`, `pytest -v` (faux LLM)
2. `image-docker` : build, run, smoke test `/health`

### Questions
- **Déclenchement :** un push sur `main` ou une pull request.
- **Pourquoi automatiser ?** Chaque modification relance les mêmes contrôles, sans oubli manuel.
- **La CI garantit-elle Qwen ?** Non. Elle teste le code avec un faux LLM ; la qualité de Qwen se mesure à part (`app.evaluate`).

---

## Qui fait quoi

| Composant | Responsabilité |
|---|---|
| Qwen / LLM | Extrait des informations à partir du texte |
| Pydantic | Vérifie structure, types et contraintes (dont quartiers) |
| Modèle ML | Estime le prix |
| Pytest | Teste le comportement du code |
| Jeu d’évaluation | Mesure le vrai LLM |
| Ruff | Qualité statique du Python |
| GitHub Actions | Relance les contrôles |
