# Compte rendu — Atelier 8 | HousePrice_AI (LLM local)

**Nom :** Imad Guidouh  
**Date :** 16/12/2026  
**Dépôt :** https://github.com/Pandox03/TP7-MLflow-DVC-HousePrice

## Objectif

Permettre à un utilisateur de décrire un logement en langage naturel. Un LLM local (Ollama / `qwen2.5:1.5b`) extrait les caractéristiques, Pydantic les valide, puis le modèle ML de l’atelier 7 (`models/model.joblib`) estime le prix en MAD.

Architecture : **Message → LLM → JSON → Pydantic → Pipeline ML → Prix MAD**. Le LLM n’estime pas le prix.

---

## 1. Installation et preuves

### Ollama et modèle téléchargé

```text
NAME                       ID              SIZE      MODIFIED
qwen2.5:1.5b               65ec06548149    986 MB    ...
moondream:latest           55fc3abd3867    1.7 GB    ...
nomic-embed-text:latest    0a109f422b47    274 MB    ...
qwen2.5:7b                 845dbda0ea48    4.7 GB    ...
llama3.2:1b                baf6a787fdff    1.3 GB    ...
```

Fichier de capture : `captures_atelier8/ollama_list.txt`  
Modèle ML présent : `models/model.joblib` (confirmé).

### Code ajouté

| Fichier | Rôle |
|---|---|
| `app/llm_test.py` | Premier appel HTTP à Ollama |
| `app/nlp.py` | Prompt + extraction JSON (`format:json`, `temperature:0`) |
| `app/schemas.py` | Schéma Pydantic `HouseFeatures` |
| `app/main.py` | Chaîne complète LLM → validation → prédiction |
| `app/validate_demo.py` | Démo validation OK / rejet |
| `requirements.txt` | + `requests`, `pydantic` |

---

## 2. Exemples d’extraction JSON

### Description A (formulation courte)

**Message :** « Maison à Maarif, 120 m², 3 chambres, 2 salles de bain, 10 ans, à 5,5 km du centre. »

```json
{
  "area_m2": 120.0,
  "bedrooms": 3,
  "bathrooms": 2,
  "age_years": 10.0,
  "distance_center_km": 5.5,
  "neighborhood": "Maarif"
}
```

Temps ≈ **4,73 s**

### Description B (formulation longue)

**Message :** « Je souhaite acheter à Maarif une maison de 120 mètres carrés, comprenant trois chambres et deux salles de bain. Elle a dix ans et se situe à cinq kilomètres et demi du centre. »

```json
{
  "area_m2": 120.0,
  "bedrooms": 3,
  "bathrooms": 2,
  "age_years": 10.0,
  "distance_center_km": 0.5,
  "neighborhood": null
}
```

Temps ≈ **4,13 s**

**Observation :** les deux formulations ne donnent pas exactement les mêmes valeurs. Le modèle a mal interprété « cinq kilomètres et demi » (0,5 au lieu de 5,5) et a omis `neighborhood` malgré « Maarif » dans la phrase. Une formulation plus littérale (nombres arabes, unités courtes) est plus fiable avec un petit modèle local.

Résultats bruts : `atelier8_results.json`

---

## 3. Validation Pydantic

Capture : `captures_atelier8/pydantic_validation.txt`

### Validation réussie

```text
Validation réussie :
area_m2=120.0 bedrooms=3 bathrooms=2 age_years=10.0
distance_center_km=5.5 neighborhood='Maarif'
```

### Validation rejetée (`area_m2 = -50`)

```text
Données rejetées :
1 validation error for HouseFeatures
area_m2
  Input should be greater than 0 [type=greater_than, input_value=-50]
```

Les données incohérentes (surface négative, etc.) sont rejetées **à l’étape Pydantic**, avant tout appel au modèle ML.

---

## 4. Prédiction finale

Capture : `captures_atelier8/prediction.txt`

```text
Décrivez le logement : Maison a Maarif de 120 m2, 3 chambres, 2 salles de bain, 10 ans, a 5.5 km du centre.

Caractéristiques extraites et validées :
{'area_m2': 120.0, 'bedrooms': 3, 'bathrooms': 2,
 'age_years': 10.0, 'distance_center_km': 5.5, 'neighborhood': 'Maarif'}

Prix estimé : 1,678,769.43 MAD
```

Commande : `python -m app.main "…"`. Le prix est produit par le pipeline joblib, pas par le LLM.

### Description incomplète

Exemple : « Je cherche un appartement de 90 m² avec deux chambres à Casablanca. »

Champs manquants : `bathrooms`, `age_years`, `distance_center_km`, `neighborhood`.  
→ aucune prédiction lancée ; l’application demande de compléter la description.

---

## 5. Tableau température (Exercice 4)

Message fixe (formulation A).

| Essai | Température | Extraction identique au 1 ? | Temps (s) | Observation |
|---|---|---|---|---|
| 1 | 0 | — (référence) | 4,32 | Maarif, 120, 3, 2, 10, 5,5 |
| 2 | 0 | Oui | 4,24 | Identique à l’essai 1 |
| 3 | 1 | Non | 4,23 | `neighborhood` = null |
| 4 | 1 | Oui | 4,59 | Retour au JSON attendu |
| 5 | 1 | Oui | 4,48 | Stable sur cet essai |

**Conclusion :** `temperature=0` favorise la stabilité. `temperature=1` augmente la variabilité (champs omis ou null) sans améliorer la qualité.

---

## 6. Réponses aux questions

### Étape 1
1. **Rôle d’Ollama :** exécuter localement un LLM et exposer une API HTTP pour l’appeler depuis Python.
2. **http://localhost:11434 :** adresse du serveur local Ollama (API chat / generate).
3. **Message vs réponse :** le message est la consigne utilisateur ; la réponse est le texte généré par le modèle.

### Étape 2
4. **JSON plutôt qu’une phrase :** format machine-lisible, parsable et validable automatiquement.
5. **Ne pas inventer :** éviter des valeurs fictives qui fausseraient la prédiction ML.
6. **Surface ou quartier manquant :** signaler les champs absents et ne pas lancer la prédiction.

### Étape 3
7. **JSON correct ≠ contenu correct :** la syntaxe peut être valide avec des valeurs fausses ou inventées.
8. **Pydantic vérifie** types, présence/contraintes (`gt`, `ge`, `le`) ; **il ne vérifie pas** la vérité métier ni l’intention réelle de l’utilisateur.
9. **Infos manquantes avant prédiction :** le modèle ML attend les mêmes features qu’à l’entraînement ; prédire avec des nulls / valeurs inventées est incorrect.

### Étape 4
10. **Comprend la phrase :** le LLM (Ollama).
11. **Estime le prix :** le modèle ML (`model.joblib`).
12. **Mêmes variables :** le pipeline a été entraîné sur un schéma fixe ; des colonnes différentes cassent le prétraitement ou biaient la prédiction.

### Synthèse
13. **LLM vs ML numérique :** le LLM interprète / génère du texte ; le modèle ML (régression) estime une valeur numérique à partir de features structurées.
14. **JSON :** interface stable entre LLM et code applicatif.
15. **Pydantic :** garde-fou avant l’inférence ML (types et contraintes).
16. **Acceptée ≠ correcte :** ex. `area_m2=12` passe les contraintes mais peut être une erreur d’extraction.
17. **Ollama :** runtime local du LLM + API HTTP.
18. **Mêmes variables :** cohérence avec l’entraînement du pipeline.
19. **Risque d’invention :** prédiction sur de fausses données, prix trompeur, décision métier erronée.
20. **Intérêt du local :** pas de clé API, données sur le poste, contrôle. **Limites :** RAM/CPU, lenteur sans GPU, qualité limitée des petits modèles, risques d’erreur d’extraction.

---

## 7. Limites constatées

- Le petit modèle `qwen2.5:1.5b` peut mal lire les nombres écrits en toutes lettres.
- Pydantic ne garantit pas la véracité.
- Sans Ollama démarré, `main.py` affiche une erreur de connexion claire.
- La prédiction dépend du modèle synthétique de l’atelier 7 ; ce n’est pas une expertise immobilière réelle.
