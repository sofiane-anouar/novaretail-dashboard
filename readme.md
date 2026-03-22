NovaRetail Dashboard (Dash + Plotly)

Ce dépôt contient :

un notebook d’analyse (Google Colab)

un dashboard interactif développé en Python avec Dash et Plotly

les fichiers de données utilisés par l’application

Prérequis

Python 3.11 ou 3.12 installé

Un terminal (PowerShell ou terminal VS Code)

Structure attendue du projet

Le projet doit respecter l’arborescence suivante :

app.py

requirements.txt

assets

styles.css

data

dataset_analytique_final.csv

campaign_performance.csv

Installation des dépendances

Dans le dossier du projet, exécuter :

pip install -r requirements.txt

Si certaines librairies ne sont pas trouvées, installer manuellement :

pip install dash dash-bootstrap-components pandas numpy plotly

Lancer le dashboard

Depuis le dossier du projet :

py app.py

L’application démarre et affiche une URL locale dans le terminal. Ouvrir cette URL dans un navigateur.

Remarques

Le dashboard fonctionne en local sans configuration supplémentaire.

La vue mensuelle présente les KPI marketing au niveau canal.

La vue journalière repose uniquement sur les leads datés afin de garantir la cohérence des indicateurs.