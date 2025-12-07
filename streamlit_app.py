import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Accidents Routiers 2024",
    page_icon="🚗",
    layout="wide"
)

st.title("Analyse des Accidents Routiers en France - 2024")

st.markdown("""
## Bienvenue sur le tableau de bord des accidents corporels

Cette application analyse les données des accidents corporels de la circulation routière en France pour l'année 2024.

### 📊 Sections disponibles

Utilisez le menu de navigation à gauche pour explorer :

- **📊 Vue d'ensemble** : Statistiques générales et métriques clés
- **📅 Analyse Temporelle** : Évolution des accidents dans le temps
- **👥 Profil des Victimes** : Caractéristiques démographiques des victimes
- **🛣️ Infrastructure** : Analyse des types de routes et intersections
- **🌦️ Conditions Météo** : Impact des conditions atmosphériques
- **🚗 Types de Véhicules** : Répartition par catégories de véhicules

### 📁 Source des données

Les données proviennent du fichier BAAC (Bulletins d'Analyse des Accidents Corporels) 
administré par l'Observatoire national interministériel de la sécurité routière (ONISR).

### ⚠️ Note importante

Les données présentées sont issues de saisies effectuées par les forces de l'ordre 
sur les lieux des accidents. Certaines informations peuvent être manquantes ou incomplètes.
""")

st.info("👈 Sélectionnez une page dans le menu latéral pour commencer l'exploration")