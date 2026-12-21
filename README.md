# FlipCheck Pro

Outil local d'aide à l'achat-revente (4 agents IA via Flask + Gemini API), interface 2 colonnes, calcul des paliers d'achat, copie de négociation, suivi du stock en `localStorage` et export/import JSON/CSV.

## Installation rapide (Windows)
1. Place `index.html`, `server.py` et `Installer_FlipCheck.bat` dans le même dossier.
2. Lance `Installer_FlipCheck.bat` (il vérifie/installe les dépendances, copie l'appli, demande la clé `GEMINI_API_KEY` de l'utilisateur et crée le raccourci).
3. Lance `FlipCheck.bat` puis ouvre `http://127.0.0.1:5173`.

## Installation manuelle
```bash
pip install -r requirements.txt
setx GEMINI_API_KEY "TA_CLE_GEMINI"
python server.py