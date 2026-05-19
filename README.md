# AnalyseDocumentaire

Application d'analyse documentaire utilisant une IA locale avec Ollama.

## Fonctionnalités

- Importation de documents
- Analyse automatique du contenu
- Génération d'un rapport en français
- Interface graphique simple
- Fonctionnement local avec Ollama

## Technologies utilisées

- Python
- PySide6
- Ollama
- Mistral

## Installation

Installer Ollama :

https://ollama.com/download/windows

Télécharger le modèle :

```bash
ollama pull mistral
```

## Lancement

```bash
python src/gui.py
```

## Construction de l'exécutable Windows

```bash
python -m PyInstaller --noconfirm --clean --windowed src/gui.py --name AnalyseDocumentaire
```

## Utilisation

1. Entrer le nom du client
2. Glisser-déposer un document
3. Cliquer sur "Générer le rapport"
4. Consulter ou sauvegarder le rapport

## Auteur

Projet de démonstration réalisé en Python.