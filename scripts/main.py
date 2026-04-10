import sqlite3
import pandas as pd
import requests
from io import StringIO
import os

# Configuration
DB_PATH = "/app/data/database.db"
DATA_URLS = {
    "produits": "https://docs.google.com/spreadsheets/d/e/2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub?gid=0&single=true&output=csv",
    "magasins": "https://docs.google.com/spreadsheets/d/e/2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub?gid=714623615&single=true&output=csv",
    "ventes": "https://docs.google.com/spreadsheets/d/e/2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub?gid=760830694&single=true&output=csv"
}

def init_db():
    """Initialise la base de données avec le schéma"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS produits (
            id TEXT PRIMARY KEY,
            nom TEXT NOT NULL,
            prix REAL CHECK(prix > 0),
            stock INTEGER               
        );
        
        CREATE TABLE IF NOT EXISTS magasins (
            id INTEGER PRIMARY KEY,
            ville TEXT NOT NULL,
            nombre_salaries INTEGER
        );
        
        CREATE TABLE IF NOT EXISTS ventes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            id_produit TEXT NOT NULL,
            id_magasin INTEGER NOT NULL,
            quantite INTEGER CHECK(quantite > 0),
            FOREIGN KEY(id_produit) REFERENCES produits(id),
            FOREIGN KEY(id_magasin) REFERENCES magasins(id)
        );
        
        CREATE TABLE IF NOT EXISTS resultats_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type_analyse TEXT NOT NULL,
            valeur REAL NOT NULL,
            date_calcul TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

def download_data():
    """Télécharge les données depuis les URLs"""
    data = {}
    for name, url in DATA_URLS.items():
        response = requests.get(url)
        response.encoding = 'utf-8-sig'  # Gestion des BOM et accents
        data[name] = pd.read_csv(StringIO(response.text))
        
        # Correction proactive des noms de colonnes
        data[name].columns = data[name].columns.str.replace(r'[^\x00-\x7F]', '', regex=True) \
                                          .str.strip() \
                                          .str.lower() \
                                          .str.replace(' ', '_')
    return data

def clean_data(raw_data):
    """Nettoie et transforme les données"""
    # Produits
    produits = raw_data["produits"].rename(columns={
        "id_rfrence_produit": "id",
        "Nom": "nom",
        "Prix": "prix",
        "Stock": "stock"
    })
    
    # Magasins
    magasins = raw_data["magasins"].rename(columns={
        "id_magasin": "id",
        "ville": "ville",
        "nombre_de_salaris": "nombre_salaries"
    })
    regions = {
        "Paris": "Île-de-France",
        "Lyon": "Auvergne-Rhône-Alpes",
        "Marseille": "Provence-Alpes-Côte d'Azur",
        "Bordeaux": "Nouvelle-Aquitaine",
        "Lille": "Hauts-de-France", 
        "Nantes": "Pays de la Loire",
        "Strasbourg": "Grand Est",
    }
    magasins["region"] = magasins["ville"].map(regions)
    
    # Ventes
    ventes = raw_data["ventes"].copy()
    ventes.columns = ventes.columns.str.encode('utf-8').str.decode('ascii', errors='ignore')
    
    ventes = ventes.rename(columns={
        "id_rfrence_produit": "id_produit",
        "id_magasin": "id_magasin",
        "date": "date",
        "quantit": "quantite"  # Uniformisez le nom (avec ou sans accent)
    })
    
    return {"produits": produits, "magasins": magasins, "ventes": ventes}

def import_data(clean_data):
    """Importe avec vérification des colonnes"""
    print(f"Colonnes après nettoyage: {clean_data['ventes'].columns}")
    
    required_columns = ["date", "id_produit", "id_magasin", "quantite"]
    missing = set(required_columns) - set(clean_data["ventes"].columns)
    if missing:
        raise ValueError(f"Colonnes manquantes: {missing}. Colonnes disponibles: {clean_data['ventes'].columns.tolist()}")
    
    """Importe les données en évitant les doublons"""
    with sqlite3.connect(DB_PATH) as conn:
        # Import produits et magasins
        clean_data["produits"].to_sql("produits", conn, if_exists="replace", index=False)
        clean_data["magasins"].to_sql("magasins", conn, if_exists="replace", index=False)
        
        # Vérification des doublons pour les ventes
        existing = pd.read_sql("SELECT date, id_produit, id_magasin FROM ventes", conn)
        
        # Renommage des colonnes pour correspondre à la table SQLite
        ventes = clean_data["ventes"].rename(columns={
            "ID Référence produit": "id_produit",
            "ID Magasin": "id_magasin",
            "Date": "date",
            "Quantite": "quantite"
        })
        if not existing.empty:
            new_ventes = clean_data["ventes"].merge(
                existing, 
                on=["date", "id_produit", "id_magasin"], 
                how="left", 
                indicator=True
            )
            new_ventes = new_ventes[new_ventes["_merge"] == "left_only"].drop(columns="_merge")
        else:
            new_ventes = clean_data["ventes"]
        
        if not new_ventes.empty:
            new_ventes.to_sql("ventes", conn, if_exists="append", index=False)
            print(f"✅ {len(new_ventes)} nouvelles ventes importées")
        else:
            print("⏭ Aucune nouvelle vente à importer")

def run_analysis():
    with sqlite3.connect(DB_PATH) as conn:
        # 1. Chiffre d'affaires total
        ca_total = pd.read_sql("""
        SELECT ROUND(SUM(p.prix * v.quantite), 2) AS ca_total
        FROM ventes v
        JOIN produits p ON v.id_produit = p.id
        """, conn)
        print("\n1. CHIFFRE D'AFFAIRES TOTAL:\n", ca_total)

        if not ca_total.empty:
            ca_total_value = float(ca_total.iloc[0, 0])
            conn.execute(
                "INSERT INTO resultats_analyses (type_analyse, valeur) VALUES (?, ?)",
                ('CA_total', ca_total_value)
            )
            conn.commit()
        else:
            print("Aucun chiffre d'affaires à enregistrer")
           # 2. Ventes par produit
        ventes_produit = pd.read_sql("""
        SELECT 
            p.nom,
            SUM(v.quantite) AS quantite,
            ROUND(SUM(p.prix * v.quantite), 2) AS ca
        FROM ventes v
        JOIN produits p ON v.id_produit = p.id
        GROUP BY p.nom
        ORDER BY ca DESC
        """, conn)
        print("\n2. VENTES PAR PRODUIT:\n", ventes_produit)
        
        # 3. Ventes par région
        ventes_region = pd.read_sql("""
        SELECT 
            m.region,
            SUM(v.quantite) AS quantite,
            ROUND(SUM(p.prix * v.quantite), 2) AS ca
        FROM ventes v
        JOIN produits p ON v.id_produit = p.id
        JOIN magasins m ON v.id_magasin = m.id
        GROUP BY m.region
        ORDER BY ca DESC
        """, conn)
        print("\n3. VENTES PAR RÉGION:\n", ventes_region)
        
         

if __name__ == "__main__":
    
     print("=== TEST D'ENCODAGE ===")
     test_data = download_data()
     for name, df in test_data.items():
        print(f"\nFichier {name} - Colonnes originales:")
        print(df.columns.tolist())
     print("=== DÉMARRAGE DU PROCESSUS ===")
    
    # Étape 1: Initialisation
     init_db()
    
    # Étape 2: Import des données
     raw_data = download_data()
     clean_data = clean_data(raw_data)
     import_data(clean_data)
    
    # Étape 3: Analyse
     run_analysis()
    
     print(" PROCESSUS TERMINÉ AVEC SUCCÈS ")