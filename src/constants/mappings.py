# Constantes de mapping
ROAD_TYPES = {
    2: "Autoroute",
    3: "Route nationale",
    4: "Route départementale",
    5: "Voie communale",
    6: "Hors réseau public",
    7: "Parking",
    8: "Route métropole urbaine"
}

INTERSECTION_TYPES = {
    2: "Intersection X",
    3: "Intersection T",
    4: "Intersection Y",
    5: "4+ branches",
    6: "Giratoire",
    7: "Place",
    8: "Passage à niveau"
}

PROFILE_TYPES = {
    1: "Plat",
    2: "Pente",
    3: "Sommet de côte",
    4: "Bas de côte"
}

TRACE_TYPES = {
    1: "Rectiligne",
    2: "Courbe à gauche",
    3: "Courbe à droite",
    4: "En S"
}

CIRCULATION_TYPES = {
    "1": "Sens unique",
    "2": "Bidirectionnelle",
    "3": "Chaussées séparées",
    "4": "Voies affectation variable"
}

INFRASTRUCTURE_TYPES = {
    1: "Tunnel",
    2: "Pont",
    3: "Bretelle échangeur",
    4: "Voie ferrée",
    5: "Carrefour aménagé",
    6: "Zone piétonne",
    7: "Zone péage",
    8: "Chantier"
}

CATV_MAP = {
    1: "Bicyclette", 2: "Cyclomoteur", 7: "VL seul", 10: "VU",
    13: "PL 3.5-7.5T", 14: "PL >7.5T", 30: "Scooter <50cm³",
    31: "Moto 50-125cm³", 33: "Moto >125cm³", 37: "Autobus",
    38: "Autocar", 50: "EDP moteur", 60: "EDP sans moteur",
    80: "VAE"
}

MOTOR_MAP = {
    1: "Hydrocarbures", 2: "Hybride", 3: "Électrique",
    4: "Hydrogène", 5: "Humaine", 6: "Autre"
}

OBS_MAP = {
    1: "Véhicule stationné", 2: "Arbre", 3: "Glissière métal",
    4: "Glissière béton", 6: "Mur/Bâtiment", 8: "Poteau",
    9: "Mobilier urbain", 13: "Fossé/Talus", 15: "Obstacle trottoir"
}

GRAV_MAP = {
    2: "Tué", 
    3: "Hospitalisé", 
    4: "Léger"
}

CHOC_MAP = {
    1: "Avant", 2: "Avant droit", 3: "Avant gauche", 4: "Arrière",
    5: "Arrière droit", 6: "Arrière gauche", 7: "Côté droit",
    8: "Côté gauche", 9: "Chocs multiples"
}

MANV_MAP = {
    1: "Sans changement direction", 2: "Même sens/file",
    5: "Contresens", 9: "S'insérant", 10: "Demi-tour",
    11: "Changeant file à gauche", 12: "Changeant file à droite",
    15: "Tournant à gauche", 16: "Tournant à droite",
    17: "Dépassant à gauche", 19: "Traversant chaussée",
    21: "Manœuvre évitement", 23: "Arrêté"
}


ATM_MAP = {
    1: "Normale",
    2: "Pluie légère",
    3: "Pluie forte",
    4: "Neige/grêle",
    5: "Brouillard",
    6: "Vent fort",
    7: "Temps éblouissant",
    8: "Temps couvert"
}

SURF_MAP = {
    1: "Normale",
    2: "Mouillée",
    3: "Flaques",
    4: "Inondée",
    5: "Enneigée",
    6: "Boue",
    7: "Verglacée",
    8: "Corps gras - huile"
}

LUM_MAP = {
    1: "Plein jour",
    2: "Crépuscule",
    3: "Nuit sans éclairage",
    4: "Nuit éclairage non allumé",
    5: "Nuit avec éclairage"
}

MOIS_MAP = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
    7: "Juillet", 8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}

JOUR_MAP = {
    1: "Lundi", 2: "Mardi", 3: "Mercredi", 4: "Jeudi",
    5: "Vendredi", 6: "Samedi", 7: "Dimanche"
}

SHORT_JOUR_MAP = {
    1: "Lun", 2: "Mar", 3: "Mer", 4: "Jeu",
    5: "Ven", 6: "Sam", 7: "Dim"
}


SEXE_MAP = {
        1: "Homme", 
        2: "Femme"
}

CATU_MAP = {
        1: "Conducteur",             
        2: "Passager", 
        3: "Piéton"
}

TRAJET_MAP = {
    1: "Domicile-Travail",
    2: "Domicile-École",
    3: "Courses-Achats",
    4: "Usage professionnel",
    5: "Promenade-Loisirs"
}
