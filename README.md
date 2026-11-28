# My Agentic Architect Blog

Parcours « Devenir architecte IA agentique d'entreprise » (nov. 2026 → mai 2027).

**Objectif final :** portfolio EIMP publié — architecture C4, 8 à 12 ADR, modèle de menaces, cadre d'évaluation, PoC Java/Spring AI fonctionnel et présentation d'architecture de 30 min.

**Site :** https://kaabimohamed.github.io/my-agentic-architect-blog/ (Docusaurus, déployé par GitHub Actions à chaque push sur `main`).

## Contenu

- [`blog/`](blog/) : les billets (un fichier Markdown par billet, avec date, tags et auteur), plus `authors.yml` et `tags.yml`.
- [`docs/`](docs/) : la section « Parcours » : présentation, carte des sujets, cas d'usage voyage, références.
- [`static/img/schemas/`](static/img/schemas/) : les schémas, au format `.drawio.svg` (une image qui s'ouvre et se modifie directement dans draw.io).
- [`outils/vocabulaire.md`](outils/vocabulaire.md) : la règle d'écriture, les termes techniques restent en anglais.
- [`outils/schemas/`](outils/schemas/) : le script qui a produit la première version des schémas, avec un style commun.
- [`src/`](src/) : la page « À propos », l'en-tête de la page d'accueil et le style du site.

## Travailler en local

```bash
npm install
npm start        # serveur de dev sur http://localhost:3000/my-agentic-architect-blog/
npm run build    # génère le site statique dans build/
```

Un nouveau billet = un fichier `blog/AAAA-MM-JJ-titre.md` avec son front matter (`slug`, `title`, `description`, `authors`, `tags`) et une ligne `<!-- truncate -->` après l'introduction.
