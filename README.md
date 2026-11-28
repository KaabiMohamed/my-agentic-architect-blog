# My Agentic Architect Blog

Parcours « Devenir architecte IA agentique d'entreprise » (nov. 2026 → mai 2027).

**Objectif final :** portfolio EIMP publié — architecture C4, 8 à 12 ADR, modèle de menaces, cadre d'évaluation, PoC Java/Spring AI fonctionnel et présentation d'architecture de 30 min.

**Site :** https://kaabimohamed.github.io/my-agentic-architect-blog/ (Docusaurus, déployé par GitHub Actions à chaque push sur `main`).

## Contenu

Tout le contenu est dans [`docs/`](docs/) :

- [`carte-des-sujets.md`](docs/carte-des-sujets.md) — les 18 sujets du panorama, notés de 0 à 3.
- [`articles/`](docs/articles/) — articles de synthèse :
  - [Anatomie d'un agent : la boucle, le harnais, et quand préférer un graphe](docs/articles/2026-11-17-anatomie-d-un-agent.md) (17/11)
  - [Rendre un agent IA rejouable : le test par simulation déterministe appliqué à l'agentique](docs/articles/2026-11-21-simulation-deterministe-agentique.md) (21/11)
  - [Le protocole A2A : faire collaborer des agents IA](docs/articles/2026-11-24-protocole-a2a.md) (24/11)
  - [mTLS : quand le client prouve aussi qui il est](docs/articles/2026-11-28-mtls.md) (28/11)
- [`podcasts/`](docs/podcasts/) — comptes rendus de podcasts.
- [`cas-usage-voyage.md`](docs/cas-usage-voyage.md) — cas d'usage fil rouge : un assistant de voyage IA de niveau entreprise.
- [`references.md`](docs/references.md) — talks et documents de référence (MCP, A2A, sécurité des agents).

## Travailler en local

```bash
npm install
npm start        # serveur de dev sur http://localhost:3000/my-agentic-architect-blog/
npm run build    # génère le site statique dans build/
```

Un nouvel article = un fichier `.md` dans `docs/articles/` ; il apparaît automatiquement dans la barre latérale.
