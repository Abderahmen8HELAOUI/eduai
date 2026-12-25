"""Entraîne et évalue les modèles EduAI.   Usage : python train.py data/students.csv"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (adjusted_rand_score, average_precision_score, brier_score_loss, confusion_matrix,
                             mean_absolute_error, mean_squared_error, precision_score, r2_score,
                             recall_score, roc_auc_score, silhouette_score)
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier, XGBRegressor

from core import ARTIFACTS, CLUSTER_COLUMNS, COLUMNS, FEATURES, LEAKAGE, PROFILES, EduAI, cluster_matrix, prepare

SEED, PASS_MARK, TARGET_RECALL, K = 42, 50, 0.80, 4
FIG = ARTIFACTS.parent / "figures"
BLUE, GREY, RED = "#2a6fdb", "#9aa3ad", "#c8483b"
rounded = lambda d: {k: round(float(v), 4) for k, v in d.items()}


def regression_metrics(y, p):
    return rounded({"r2": r2_score(y, p), "mae": mean_absolute_error(y, p), "rmse": mean_squared_error(y, p) ** 0.5})


def classification_metrics(y, p, t):
    hat = p >= t
    return rounded({"roc_auc": roc_auc_score(y, p), "pr_auc": average_precision_score(y, p),
                    "brier": brier_score_loss(y, p), "recall": recall_score(y, hat),
                    "precision": precision_score(y, hat), "flagged": hat.mean(), "threshold": t})


def threshold_for_recall(y, p, target=TARGET_RECALL):
    """Plus grand seuil qui détecte au moins `target` des échecs."""
    return float(np.quantile(p[np.asarray(y) == 1], 1 - target, method="lower"))


def save(name):
    sns.despine()
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=150)
    plt.close()


def main(csv):
    FIG.mkdir(exist_ok=True), ARTIFACTS.mkdir(exist_ok=True)
    sns.set_theme(style="ticks", font_scale=0.95)
    df = pd.read_csv(csv)
    x, y = prepare(df), df["exam_score"]
    fail = (y < PASS_MARK).astype(int)
    tr, te = train_test_split(df.index, test_size=0.2, random_state=SEED, stratify=fail)
    out = {"n_rows": len(df), "n_train": len(tr), "n_test": len(te), "fail_rate": round(float(fail.mean()), 4)}

    # ---------- 1. Régression ----------
    mono = tuple(FEATURES.values())
    params = dict(n_estimators=500, learning_rate=0.05, max_depth=4, min_child_weight=20, subsample=0.8,
                  colsample_bytree=0.8, monotone_constraints=mono, n_jobs=-1, random_state=SEED)
    regs = {"Moyenne (référence)": DummyRegressor(),
            "Régression linéaire": make_pipeline(StandardScaler(), LinearRegression()),
            "Random Forest": RandomForestRegressor(200, min_samples_leaf=20, max_features=0.5, n_jobs=-1, random_state=SEED),
            "XGBoost": XGBRegressor(**params)}
    cv = KFold(5, shuffle=True, random_state=SEED)
    out["regression_cv"] = {}
    for name, m in regs.items():
        oof = cross_val_predict(m, x.loc[tr], y[tr], cv=cv)
        out["regression_cv"][name] = regression_metrics(y[tr], oof)
        print("régression", name, out["regression_cv"][name], flush=True)
    margin = float(np.quantile(np.abs(y[tr] - oof), 0.80))  # oof du dernier modèle = XGBoost
    reg = regs["XGBoost"].fit(x.loc[tr], y[tr])
    pred = np.clip(reg.predict(x.loc[te]), 0, 100)
    out["regression_test"] = regression_metrics(y[te], pred)
    out["interval"] = rounded({"margin": margin, "coverage_test": (np.abs(y[te] - pred) <= margin).mean()})

    # Démonstration de la fuite : une seule variable post-examen suffit presque à « prédire » la note
    leak = LinearRegression().fit(df.loc[tr, ["questions_correct", "questions_attempted"]], y[tr])
    out["leakage_demo"] = regression_metrics(y[te], leak.predict(df.loc[te, ["questions_correct", "questions_attempted"]]))
    # Les variables écartées apportent-elles quelque chose ?
    everything = pd.get_dummies(df.drop(columns=LEAKAGE + ["exam_score"]), dtype=float)
    free = {k: v for k, v in params.items() if k != "monotone_constraints"}
    out["all_features_test"] = regression_metrics(
        y[te], XGBRegressor(**free).fit(everything.loc[tr], y[tr]).predict(everything.loc[te]))
    out["n_all_features"] = everything.shape[1]

    # ---------- 2. Classification du risque d'échec ----------
    clfs = {"Régression logistique": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
            "Random Forest": RandomForestClassifier(200, min_samples_leaf=20, n_jobs=-1, random_state=SEED),
            "XGBoost": XGBClassifier(**{**params, "monotone_constraints": tuple(-v for v in mono)})}
    scv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    out["classification_cv"] = {}
    for name, m in clfs.items():
        oof = cross_val_predict(m, x.loc[tr], fail[tr], cv=scv, method="predict_proba")[:, 1]
        t = threshold_for_recall(fail[tr], oof)
        out["classification_cv"][name] = classification_metrics(fail[tr], oof, t)
        print("classification", name, out["classification_cv"][name], flush=True)
    threshold = t
    clf = clfs["XGBoost"].fit(x.loc[tr], fail[tr])
    prob = clf.predict_proba(x.loc[te])[:, 1]
    out["classification_test"] = classification_metrics(fail[te], prob, threshold)
    out["classification_test_05"] = classification_metrics(fail[te], prob, 0.5)
    cm = confusion_matrix(fail[te], prob >= threshold)
    out["confusion_test"] = cm.tolist()

    # Équité : le modèle n'utilise pas ces variables, mais on vérifie ses effets par groupe
    out["fairness"] = {}
    test = df.loc[te].assign(fail=fail[te], flag=prob >= threshold)
    for col in ["gender", "family_income", "school_type", "urban_rural"]:
        out["fairness"][col] = {g: rounded({"n": len(d), "fail_rate": d.fail.mean(), "recall": d.flag[d.fail == 1].mean(),
                                            "false_alarm": d.flag[d.fail == 0].mean()}) for g, d in test.groupby(col)}

    # ---------- 3. Clustering K-Means++ ----------
    z = cluster_matrix(x.loc[tr])
    scaler = StandardScaler().fit(z)
    zs = scaler.transform(z)
    out["clustering"] = []
    for k in range(2, 8):
        runs = [KMeans(k, init="k-means++", n_init=10, random_state=s).fit(zs) for s in (0, 1, 2)]
        out["clustering"].append({"k": k, "inertia": round(runs[0].inertia_),
                                  "silhouette": round(float(silhouette_score(zs, runs[0].labels_, sample_size=10000, random_state=0)), 3),
                                  "stability_ari": round(min(adjusted_rand_score(runs[0].labels_, r.labels_) for r in runs[1:]), 3)})
        if k == K:
            km = runs[0]
    centers = pd.DataFrame(km.cluster_centers_, columns=CLUSTER_COLUMNS)
    names = {}
    for key, col, pick in [("intensif", "study_hours_per_day", "idxmax"), ("serein", "stress_level", "idxmin"),
                           ("fragile", "previous_exam_score", "idxmin")]:
        names[getattr(centers.drop(index=list(names))[col], pick)()] = key
    names[(set(range(K)) - set(names)).pop()] = "acquis"

    # ---------- Sauvegarde (formats lisibles, sans pickle) ----------
    reg.get_booster().save_model(ARTIFACTS / "regressor.json")
    clf.get_booster().save_model(ARTIFACTS / "classifier.json")
    meta = {"version": "1.0.0", "features": COLUMNS, "pass_mark": PASS_MARK, "threshold": threshold, "interval_margin": margin,
            "kmeans": {"mean": scaler.mean_.tolist(), "std": scaler.scale_.tolist(),
                       "centroids": km.cluster_centers_.tolist(), "profiles": [names[i] for i in range(K)]}}
    (ARTIFACTS / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    engine = EduAI()
    test["profile"] = engine.profile(x.loc[te])
    cols = CLUSTER_COLUMNS + ["exam_score", "fail"]
    summary = test.groupby("profile")[cols].mean().assign(share=test.profile.value_counts(normalize=True))
    out["profiles_test"] = {p: rounded(r) for p, r in summary.to_dict("index").items()}
    sample = [engine.recommend(x.loc[[i]]) for i in te[:2000]]
    base = engine.score(x.loc[te[:2000]])
    tops = pd.Series([s["items"][0]["label"] if s["items"] else "Aucune" for s in sample]).value_counts(normalize=True)
    out["recommendations"] = {"top_lever_share": rounded(tops),
                              "median_potential_gain": round(float(np.median([s["potential_score"] - b for s, b in zip(sample, base)])), 1)}
    gain = pd.Series(reg.get_booster().get_score(importance_type="total_gain"))
    out["importance"] = rounded((gain / gain.sum()).sort_values(ascending=False))
    (ARTIFACTS / "metrics.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # ---------- Figures ----------
    plt.figure(figsize=(5.5, 5))
    plt.hexbin(y[te], pred, gridsize=45, cmap="Blues", mincnt=1)
    plt.plot([0, 100], [0, 100], color=RED, lw=1, ls="--")
    plt.xlabel("Note réelle"), plt.ylabel("Note prédite"), plt.title(f"Régression XGBoost, test (R² = {out['regression_test']['r2']:.3f})")
    save("regression_reel_vs_predit.png")

    plt.figure(figsize=(7, 4))
    imp = pd.Series(out["importance"])
    sns.barplot(x=imp.values * 100, y=imp.index, color=BLUE)
    plt.xlabel("Part du gain total (%)"), plt.ylabel(""), plt.title("Importance des variables (régression)")
    save("importance_variables.png")

    plt.figure(figsize=(4.8, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False,
                xticklabels=["Non signalé", "Signalé"], yticklabels=["Réussite", "Échec"])
    plt.xlabel("Prédiction"), plt.ylabel("Réalité"), plt.title(f"Matrice de confusion (seuil {threshold:.2f})")
    save("matrice_confusion.png")

    c = pd.DataFrame(out["clustering"])
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
    for ax, col, title in zip(axes, ["inertia", "silhouette"], ["Méthode du coude (inertie)", "Score de silhouette"]):
        ax.plot(c.k, c[col], marker="o", color=GREY)
        ax.plot(K, c.loc[c.k == K, col], marker="o", ms=10, color=BLUE)
        ax.set(xlabel="Nombre de profils k", title=title)
    save("choix_k.png")

    plt.figure(figsize=(8.5, 3.6))
    heat = pd.DataFrame(km.cluster_centers_, columns=CLUSTER_COLUMNS, index=[PROFILES[names[i]][0] for i in range(K)])
    sns.heatmap(heat, annot=True, fmt="+.1f", cmap="RdBu_r", center=0, cbar_kws={"label": "écarts-types"})
    plt.xticks(rotation=25, ha="right"), plt.title("Centres des profils (écart à la moyenne)")
    save("profils.png")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/students.csv")
