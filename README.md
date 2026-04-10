## 🎯 Objectif de l’environnement

Ce projet s’inscrit dans la mise en place d’un environnement de développement moderne pour le Data Engineering.

L’objectif est de disposer d’une stack complète, reproductible et scalable, comprenant :

- 🐳 **Docker Desktop** : pour la containerisation des services
- 💻 **Visual Studio Code** connecté à WSL : pour un environnement de développement Linux performant
- 🐘 **PostgreSQL** : base de données relationnelle exécutée dans un container
- 🐍 **Python** : pour le traitement et l’analyse des données (ETL)
- 📦 **Environnement reproductible** : configuration portable et facilement déployable

---

## 🧱 Objectifs techniques

- Isoler les services via Docker
- Garantir la reproductibilité des environnements
- Faciliter le développement avec WSL
- Structurer un pipeline de données (ETL)
- Simuler une architecture proche des standards en entreprise

---

## 🚀 Résultat attendu

Un environnement complet permettant de :

- développer et tester des pipelines de données
- manipuler des bases de données en local
- exécuter des scripts Python dans des containers
- reproduire facilement le projet sur une autre machine
# 📊 Analyse des Ventes d’une PME

## 🚀 Description

Ce projet a pour objectif de construire un pipeline de données complet permettant :

- d’ingérer des données de ventes (produits, magasins, transactions)
- de nettoyer et transformer les données
- de calculer des indicateurs clés (KPI)
- d’automatiser le processus via Docker

## 🧱 Architecture du projet
Bonjour/
├── data/ # Données sources (Excel, CSV)
├── scripts/ # Scripts Python (ETL)
├── docker/ # Configuration Docker
├── README.md # Documentation
└── requirements.txt # Dépendances Python


---

## ⚙️ Technologies utilisées

- Python (pandas, numpy)
- Docker & Docker Compose
- SQLite (base de données)
- Linux (WSL)

---

## 🔄 Pipeline ETL

### 1. Extraction
- Lecture des fichiers Excel contenant :
  - produits
  - magasins
  - ventes

### 2. Transformation
- Nettoyage des colonnes (encodage, noms)
- Harmonisation des données
- Agrégation des ventes

### 3. Chargement
- Insertion dans une base SQLite
- Calcul des indicateurs business

---

## 📊 Résultats

### 💰 Chiffre d’affaires total
- **5268.78**

### 📦 Ventes par produit
- Produit D → meilleur CA
- Produit E
- Produit A

### 🗺️ Ventes par région
- Auvergne-Rhône-Alpes
- PACA
- Nouvelle-Aquitaine
- Île-de-France

---


## 🐳 Lancer le projet avec Docker

### 1. Aller dans le dossier docker

```bash
cd docker

2. Lancer les containers
docker compose up -d --build
3. Vérifier les containers
docker ps
4. Voir les logs
docker logs -f docker-app-1
🧪 Exécution manuelle (optionnel)
cd scripts
python3 main.py
