# Schémas du blog

Chaque schéma est un fichier `.drawio.svg` dans `static/img/schemas/` : une image SVG qui embarque
le diagramme draw.io complet. Pour le retoucher, ouvre-le directement dans draw.io
(app.diagrams.net ou l'application de bureau) et enregistre-le au même endroit.

Les fichiers Python de ce dossier ont servi à produire la première version de chaque schéma,
avec un style commun (voir `schemas.py`). Pour tout régénérer :

```bash
python3 outils/schemas/generer.py
```

Attention : régénérer écrase les retouches faites dans draw.io.
