# Compte rendu — TP7 MLflow et DVC (HousePrice AI)

**Nom :** Imad Guidouh  
**Date :** 16/12/2026

## 1. Premier Run MLflow (étape 3)

| À observer | Ce que j'ai vu |
|---|---|
| Run ID | `47136f71578e4d76b548e8b006b98a63` (RF 100/8) |
| Paramètres | `model_type=random_forest`, `n_estimators=100`, `max_depth=8`, `test_size=0.2`, `dataset_rows=600` |
| Métriques | `mae_mad≈87122.54`, `rmse_mad≈105467.88`, `r2≈0.9796` |
| Artefact | dossier modèle `houseprice_model` |

### Questions
1. **mlflow.db** stocke métadonnées (expériences, runs, paramètres, métriques, registre). **mlartifacts** stocke les fichiers lourds (modèles sérialisés).
2. Sans serveur, le tracking URI HTTP échoue (connexion refusée) : le run n'est pas enregistré dans l'UI.
3. Experiment = groupe d'essais ; Run = une exécution précise.
4. Paramètre = `n_estimators` ; métrique = `rmse_mad` ; artefact = le modèle loggé.
5. Mieux que `model.joblib` seul : on garde réglages, métriques, historique et comparaison.

## 2. Comparaison des 4 Runs (étape 4)

![Comparaison des 4 runs](captures/compare_4_runs.png)

| Run | model_type | n_estimators / max_depth | rmse_mad | r2 |
|---|---|---|---|---|
| 1 | random_forest | 100 / 8 | 105467.88 | 0.9796 |
| 2 | linear | sans objet | **86989.54** | **0.9861** |
| 3 | random_forest | 50 / 4 | 125556.95 | 0.9711 |
| 4 | random_forest | 200 / 12 | 104347.85 | 0.9801 |

**Meilleur Run :** linéaire (`1082151e...`) car **RMSE le plus petit** (et meilleur R²).  
Sur ce jeu synthétique, un modèle plus complexe (RF) n'est pas forcément meilleur.

## 3. Model Registry (étape 5)

![Model Registry](captures/mlflow_models.png)

- Modèle : `HousePriceRegressor`
- Version : 1
- Alias : `champion`
- Run champion : `1082151ec0264336b2fd7d8946a728e0` (**linear**, pas Random Forest)

Si on relance `register_champion.py`, une nouvelle version peut être créée et l'alias `champion` est déplacé vers le Run au plus petit RMSE du moment.

## 4. DVC — versions de données (étapes 6-7)

| Version | Commit | md5 dataset | 1er prix (Sidi Maarouf) |
|---|---|---|---|
| V1 | `35597c3` | `56033209ca588e32bde6947e43ffcaae` | **2248977** |
| V2 (+5 %) | `e8098b9` | `06c6e5112bb666f04143c96a8fe5339a` | **2361426** |

Preuve de restauration V1 :
- `Get-FileHash` → `56033209CA588E32BDE6947E43FFCAAE`
- première ligne de données → prix `2248977`

### Questions
1. Dans le `.dvc`, le **md5** (et la taille) change entre V1 et V2.
2. Les Runs de l'étape 5 ont été entraînés sur V1 : ils ne correspondent plus à V2.
3. La restauration marche hors-ligne car le cache DVC local contient déjà les fichiers.
4. En équipe : configurer un **dvc remote** et faire `dvc push` / `dvc pull`.

## 5. Pipeline DVC (étape 8)

```text
data/raw/house_prices.csv.dvc
            |
          train
```

- 1er `dvc repro` : exécute `train`, crée `dvc.lock`
- 2e `dvc repro` : `Stage 'train' didn't change, skipping`
- Après `n_estimators: 150` : `dvc status` signale le paramètre modifié, puis `dvc repro` relance

### Questions
1. Une étape se relance si deps / params / outs changent.
2. `dvc.lock` fige les empreintes exactes utilisées.
3. `dvc repro` ne relance que si nécessaire ; `python src/train.py` relance toujours.

## 6. Traçabilité du dernier Run (étape 9)

| Run ID (MLflow) | Empreinte dataset (DVC) | Commit Git |
|---|---|---|
| `17cbf7b1bf2247d788ea29cb505a6d07` | `06c6e5112bb666f04143c96a8fe5339a` | `f82368e` |

## 7. Synthèse

1. **Git** = versions du code et des pointeurs ; **DVC** = versions des données/pipelines ; **MLflow** = expériences, métriques, modèles.
2. Pour un vieux Run : Run ID → params/metrics/artefacts MLflow ; commit Git → code ; md5 DVC (`dvc.lock`) → dataset.
3. Non, le meilleur R² ne suffit pas (données, biais, coût, stabilité, monitoring…).
4. Relier Run ↔ données évite d'utiliser un modèle entraîné sur une autre version du dataset.

## Captures jointes
- `captures/compare_4_runs.png`
- `captures/mlflow_models.png` (registry + alias champion)
- `captures/mlflow_home.png` (expérience HousePrice-AI)
- `dvc_dag.txt` / sortie `dvc dag`
- `restore_proof.txt`
