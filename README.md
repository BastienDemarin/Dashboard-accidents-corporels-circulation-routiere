# README

Ce projet est un tableau de bord réalisé avec streamlit sur les données des accidents de la routes qui se sont produit en France en 2024.

## Utilisation

```
streamlit run stream_app.py
```

## Fonctionnalités et Sections du Tableau de Bord

Le tableau de bord est organisé en plusieurs sections thématiques, accessibles via le menu de navigation latéral gauche :

| Section | Description |
| :--- | :--- |
| **📊 Vue d'ensemble** | Statistiques générales, métriques clés et résumés des données. |
| **📅 Analyse Temporelle** | Évolution des accidents selon l'heure, le jour, le mois et la saison. |
| **👥 Profil des Victimes** | Caractéristiques démographiques des victimes (âge, sexe, catégorie d'usager). |
| **🛣️ Infrastructure** | Analyse des accidents selon les types de routes (autoroute, nationale, départementale) et les caractéristiques des lieux (intersection, pleine voie). |
| **🌦️ Conditions Météo** | Impact des conditions atmosphériques (pluie, neige, vent, etc.) sur la survenue des accidents. |
| **🚗 Types de Véhicules** | Répartition des accidents et des victimes par catégories de véhicules impliqués (voitures, motos, vélos, etc.). |

### Exemples de Visualisations

Voici un aperçu des pages disponibles :

| Visualisation | Description |
| :---: | :--- |
| ![Tableau de bord générale](output/dashboard_page.png) |Tableau de bord générale|
| ![Temporalité](output/temporelle_page.png) |Temporalité|
| ![Description des victimes](output/victimes_page.png) |Description des victimes|
| ![Exploraton des données](output/exploration_page.png) |Exploraton des données|
| ![Fiches récapitulatives](output/fiche_page.png) |Fiches récapitulatives|


---

## 📁 Source des Données

Les données analysées proviennent du fichier **BAAC (Bulletins d'Analyse des Accidents Corporels)**.

* **Administrateur :** Observatoire national interministériel de la sécurité routière (**ONISR**).
* **Période :** Année 2024.

---

## ⚠️ Note Importante et Limites des Données

Il est crucial de noter que :

* Les informations sont issues des **saisies effectuées par les forces de l'ordre** (Police, Gendarmerie) sur les lieux des accidents.
* Certaines variables peuvent être **manquantes ou incomplètes** en raison des conditions de collecte.
* Ce tableau de bord présente une analyse statistique et ne doit pas être interprété comme une source de données officielle sans vérification auprès de l'ONISR.

---


