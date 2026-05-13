# computeFOV

Application pour analyser si un humain est complètement dans le champ de vision (FOV) d'une caméra en fonction de différents paramètres.

## Description

Ce programme permet de visualiser en 3D le champ de vision d'une caméra et de vérifier si un humain de taille donnée est entièrement visible à une distance spécifiée. 

L'utilisateur peut ajuster :
- Le FOV horizontal et vertical (en degrés)
- La hauteur de la camera (Zcam)
- La taille de l'humain (1.65m, 1.75m, 1.85m)
- La distance de test (2m, 2.5m, 3m)

## Fonctionnalités

- Visualisation 3D interactive du FOV de la caméra
- Représentation de l'humain sous forme de rectangle
- Indication visuelle de la visibilité (vert = visible, rouge = non visible)
- Interface graphique web avec contrôles pour ajuster tous les paramètres (Streamlit)
- Mise à jour du plot en temps réel sans bouton nécessaire

## Prérequis

- Python 3.x
- Les dépendances listées dans `requirements.txt`

## Installation

### Option 1: Direct installation (not recommended for production)
```bash
pip install -r requirements.txt
```

### Option 2: Using a virtual environment (recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Utilisation

```bash
streamlit run fovStreamCompute.py
```

L'application lancera une interface web dans votre navigateur par défaut avec :

- Des curseurs pour ajuster le FOV horizontal et vertical
- Un curseur pour ajuster la hauteur de la caméra (Zcam)
- Des listes déroulantes pour sélectionner la taille de l'humain et la distance de test
- Une mise à jour automatique du plot quand vous modifiez les paramètres

## Interprétation des résultats

- La caméra est représentée par un point rouge à l'origine (0, 0, Zcam)
- Le FOV est montré par une pyramide bleue dont la base est à la distance de test
- L'humain est représenté par un rectangle :
  - Vert si complètement dans le FOV
  - Rouge si partiellement ou totalement hors du FOV
- Le plancher est montré en gris en pointillés

## Algorithme

Le programme vérifie si l'humain est entièrement contenu dans le volume du FOV en comparant :

1. Les limites horizontales de l'humain vs celles du FOV à la distance donnée
2. Les limites verticales de l'humain vs celles du FOV à la distance donnée

Les limites du FOV à distance X sont calculées comme :

- Largeur horizontale = 2 × X × tan(FOV_h/2)
- Hauteur verticale = 2 × X × tan(FOV_v/2)

Centré sur la position de la caméra (0, 0, Zcam).

## Versions disponibles

Cette repository contient deux versions de l'application :

- `fovCompute.py`: Version originale utilisant tkinter (interface desktop)
- `fovStreamCompute.py`: Version Streamlit recommandée (interface web moderne)