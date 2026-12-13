---
title: Context engineering et RAG
sidebar_label: Context engineering et RAG
sidebar_position: 11
description: "Composer et budgéter la context window d'un agent, et y faire entrer les bons documents : chunking, embeddings, recherche hybride, reranking, citations, evals."
---

# Context engineering et RAG

Le *context engineering* est la discipline qui décide, à chaque appel, de ce qui entre dans la context window du modèle ; le RAG (*retrieval-augmented generation*) est l'une de ses techniques : aller chercher des extraits de documents pertinents et les y insérer avant de générer.

:::tip En bref
- Le modèle ne sait que ce qui est dans sa context window à cet appel. Tout le reste (historique, mémoire, documents, résultats d'outils) est une décision du harness.
- Un contexte plus long n'est pas un contexte meilleur : la qualité baisse quand il s'allonge et se remplit de bruit. On le budgète comme une ressource rare.
- Un RAG de production n'est pas « embeddings + top-k » : chunking soigné, recherche hybride (lexicale + vectorielle), reranking, filtres de droits, citations.
- Le RAG ne convient qu'au texte relativement stable. Une donnée structurée se lit par une requête ou un outil ; une donnée qui change (prix, disponibilité) par un outil temps réel.
- On évalue séparément le retrieval (recall@k) et la génération (groundedness) : sinon on ne sait pas qui corriger.
- Un document récupéré est une donnée non fiable, et les droits d'accès s'appliquent **dans** la requête de retrieval, pas après.
:::

## Le concept

### Ce qui entre dans la context window

| Composant | Contenu | Qui le contrôle | Stabilité |
|---|---|---|---|
| System prompt | rôle, règles, format de sortie | l'équipe (voir [Prompt registry](./prompt-registry.md)) | stable, versionné |
| Définitions d'outils | nom, description, input schema de chaque outil | l'équipe, ou des serveurs MCP tiers | stable par session |
| Historique | messages de l'utilisateur et de l'assistant | la conversation | croît à chaque tour |
| Résultats d'outils | sorties JSON, fichiers lus, erreurs | les outils | croît vite, souvent volumineux |
| Mémoire | faits retenus d'une session précédente (préférences, décisions) | le harness ou un outil de mémoire | persistante |
| Documents récupérés | extraits (chunks) issus du RAG | le pipeline de retrieval | change à chaque requête |

La boucle qui assemble ce contexte à chaque tour est décrite dans [Agent loop et harness](./agent-loop-et-harness.md). Cette fiche porte sur **ce qu'on y met**.

### Vocabulaire du RAG

| Terme | Sens |
|---|---|
| chunk | fragment d'un document, l'unité indexée et récupérée |
| embedding | vecteur de nombres qui représente le sens d'un texte ; deux textes proches ont des vecteurs proches |
| index vectoriel | structure qui retrouve les vecteurs les plus proches d'un vecteur de requête (ANN, *approximate nearest neighbors*), par exemple HNSW |
| recherche lexicale | recherche par mots (BM25, full-text search) : forte sur les termes exacts, codes, références |
| recherche hybride | lexicale et vectorielle combinées, puis fusionnées (par exemple par *Reciprocal Rank Fusion*) |
| reranker | modèle qui reclasse une courte liste de candidats en lisant la requête et chaque chunk ensemble (*cross-encoder*) |
| grounding | la réponse s'appuie sur les sources fournies et peut les citer |

## Le problème résolu

### Pourquoi le contexte se gère

Trois contraintes font du contexte une ressource à budgéter :

- **La taille est finie**, et chaque token coûte en latence et en argent, à chaque tour.
- **La qualité se dégrade avec la longueur.** Une information noyée au milieu d'un long contexte est moins bien exploitée qu'au début ou à la fin (effet étudié sous le nom de *lost in the middle*). Les praticiens parlent de *context rot* : plus le contexte grossit, moins le modèle s'y retrouve, même loin de la limite.
- **Le bruit distrait.** Dix chunks dont deux sont pertinents donnent souvent une moins bonne réponse que les deux seuls bons. Un résultat d'outil de 40 Ko dont trois champs servent pollue tous les tours suivants.

Sans gestion explicite, un agent qui travaille longtemps finit par oublier ses instructions, répéter des appels, ou citer un vieux résultat d'outil à la place du nouveau.

### Pourquoi le RAG existe

Le modèle ne connaît ni les documents internes de l'entreprise, ni leurs dernières versions. Deux alternatives sont écartées :

| Option écartée | Problème |
|---|---|
| Tout mettre dans le contexte | impossible au-delà d'un petit corpus ; coût à chaque appel ; qualité dégradée |
| Fine-tuner le modèle sur les documents | le modèle n'apprend pas des faits citables de façon fiable ; mise à jour lente ; pas de citation ; pas de contrôle d'accès par document |

Le RAG garde la connaissance **hors du modèle**, dans un index que l'on met à jour, filtre et audite comme n'importe quelle donnée.

## Comment ça marche

### Budgéter le contexte

Un budget explicite par composant force les arbitrages. Les proportions ci-dessous sont un **point de départ à calibrer** par des evals, pas une norme.

| Composant | Point de départ | Levier quand ça déborde |
|---|---|---|
| System prompt + outils | 10 à 20 % | moins d'outils exposés à la fois, descriptions plus courtes, skills chargées à la demande |
| Documents récupérés | 20 à 30 % | moins de chunks, reranking plus sélectif |
| Résultats d'outils | variable | réponses compactes côté outil, gros résultats écrits dans un fichier ou un store, référencés par un identifiant |
| Historique | le reste | compaction, fenêtre glissante |
| Réserve pour la réponse | fixe | `max_tokens` dimensionné pour la sortie attendue |

[![Composition de la context window d'un agent : system prompt et définitions d'outils stables en tête, mémoire et documents récupérés sélectionnés pour la requête, historique et résultats d'outils qui croissent à chaque tour, réserve pour la réponse ; à côté, les leviers : skills à la demande, top-k et reranking, compaction, résultats d'outils déportés](/img/schemas/contexte-composition.drawio.svg)](pathname:///img/schemas/contexte-composition.drawio.svg)

*La context window est un budget : la partie stable en tête (et cacheable), la partie qui croît en dessous, chaque bloc avec son levier.*

L'ordre compte aussi. Mettre la partie stable (system prompt, outils) en tête et la partie variable en fin permet le *prompt caching* des fournisseurs, qui réutilise le préfixe identique d'un appel à l'autre.

### Compaction

Quand l'historique approche de la limite, le harness le **compacte** : il remplace les anciens tours par un résumé et garde les derniers tels quels. Trois techniques, souvent combinées :

| Technique | Ce qui est retiré | Risque |
|---|---|---|
| Effacer les anciens résultats d'outils | les sorties brutes déjà exploitées | l'agent rappelle l'outil s'il en a encore besoin |
| Fenêtre glissante | les tours les plus anciens | perte d'une décision prise tôt |
| Résumé (compaction) | l'historique ancien, remplacé par un résumé produit par le modèle | le résumé oublie un détail décisif (un identifiant, une contrainte) |

La parade au dernier risque : ce qui doit survivre (identifiants, décisions, contraintes de l'utilisateur) ne doit pas dépendre du résumé. Il vit dans un **état structuré** tenu par le code (voir [State graphs](./state-graphs-langgraph.md) et [Slots avec preuves](./slots-avec-preuves.md)) et réinjecté à chaque tour.

### Mémoire court terme et long terme

| | Court terme | Long terme |
|---|---|---|
| Portée | la session ou le thread en cours | plusieurs sessions |
| Support | l'historique, l'état du graphe, un checkpointer | une base (clé-valeur, documents, index vectoriel), des fichiers de notes |
| Écriture | automatique, à chaque tour | décidée : par le code, ou par l'agent via un outil `remember` |
| Lecture | toujours présente dans le contexte | récupérée quand elle est pertinente (souvent par retrieval) |
| Risque principal | débordement, compaction lossy | souvenir faux ou périmé, fuite entre utilisateurs, donnée personnelle conservée sans base légale |

La mémoire long terme est un RAG sur des données produites par l'agent lui-même. Elle hérite donc de tous ses problèmes, plus un : l'agent peut y écrire une erreur qui le trompera plus tard. Écrire en mémoire est une écriture comme une autre : bornée, tracée, et révocable par l'utilisateur.

### Le pipeline RAG : ingestion et requête

[![Pipeline RAG en deux temps : à l'ingestion, les documents sources sont extraits, découpés en chunks avec métadonnées et droits, transformés en embeddings et indexés dans Postgres avec pgvector et un index full-text ; à la requête, la question est réécrite, une recherche hybride lexicale et vectorielle est filtrée par les droits de l'utilisateur, fusionnée, rerankée, puis les meilleurs chunks entrent dans le contexte et le modèle répond avec des citations](/img/schemas/rag-pipeline.drawio.svg)](pathname:///img/schemas/rag-pipeline.drawio.svg)

*Deux pipelines qui partagent un index : l'ingestion prépare, la requête sélectionne. Les droits sont posés à l'ingestion et appliqués dans la requête.*

**Ingestion** (hors ligne, à chaque mise à jour d'un document) :

1. **Extraire** le texte et la structure (titres, sections, tableaux) du PDF, du HTML ou du CMS.
2. **Découper** en chunks. Découper selon la structure (une section, une règle) vaut mieux qu'une taille fixe aveugle ; un léger chevauchement évite de couper une phrase décisive. La taille se calibre : trop petit, le chunk perd son contexte ; trop gros, il dilue la similarité et coûte des tokens.
3. **Enrichir** chaque chunk : identifiant du document, version, section, date d'effet, langue, et les **droits** (tenant, rôles). Ajouter au chunk un court rappel de son contexte (« Conditions de vente 2026, section Annulation ») améliore le retrieval ; Anthropic décrit cette technique sous le nom de *contextual retrieval*.
4. **Calculer l'embedding** avec un modèle d'embedding fixé et versionné. Changer de modèle impose de tout réindexer : les vecteurs de deux modèles ne sont pas comparables.
5. **Indexer** : vecteur, texte (pour le lexical) et métadonnées dans le même enregistrement.

**Requête** (en ligne, à chaque question) :

1. **Réécrire** la question si besoin : résoudre « et pour le retour ? » avec l'historique, extraire des filtres (marque, date, type de tarif).
2. **Rechercher en hybride**, avec les filtres de droits et de métadonnées dans la requête elle-même.
3. **Fusionner** les deux listes (Reciprocal Rank Fusion : chaque document marque `1 / (k + rang)` dans chaque liste, on additionne).
4. **Reranker** les 30 à 100 candidats et en garder une poignée (points de départ à calibrer).
5. **Composer** le contexte : chunks délimités, chacun avec son identifiant de source.
6. **Générer** avec citations : le modèle cite les identifiants de chunks ; le code vérifie que chaque identifiant cité a bien été fourni.

### Fraîcheur de l'index

L'index est en retard sur les documents par construction. Ce retard est une **exigence non fonctionnelle** à écrire, pas un accident :

| Exigence | Exemple de cible | Pourquoi |
| --- | --- | --- |
| délai entre publication d'un document et sa disponibilité au retrieval | moins d'une heure pour les conditions de vente | une règle publiée mais absente de l'index fait répondre l'agent avec l'ancienne |
| retrait d'un document supprimé ou révoqué | même délai, ou plus court | un document retiré pour erreur ou pour droits ne doit plus être cité |
| fraîcheur visible | date d'indexation dans chaque résultat | l'agent et l'utilisateur savent de quand date la source |
| alerte sur ingestion en échec | âge du dernier document indexé, par source | une ingestion arrêtée ne produit aucune erreur côté requête |

Une donnée dont le délai acceptable se compte en secondes (prix, disponibilité) n'a rien à faire dans l'index : c'est un outil temps réel.

### pgvector ou base vectorielle dédiée

Pour un architecte qui a déjà Postgres en production, pgvector évite un composant de plus : vecteurs, texte, métadonnées et droits vivent dans la même table, et le filtre de droits est une condition de la requête. Chaque chunk porte :

| Champ | Rôle | Pourquoi |
| --- | --- | --- |
| identifiant du document et version | relier le chunk à sa source exacte | citer, réindexer une version, purger un document |
| tenant | à qui appartient le document | le filtre de droits s'applique dans la requête |
| section | où se trouve le passage | la citation renvoie à un endroit lisible |
| date d'effet | à partir de quand la règle s'applique | filtrer les conditions en vigueur à une date donnée |
| texte et index plein texte | la recherche lexicale | codes, références et noms propres |
| embedding (dimension fixée par le modèle) | la recherche vectorielle | les paraphrases ; un index ANN de type HNSW |
| date d'indexation | la fraîcheur | voir l'exigence ci-dessus |

La requête lance les deux recherches avec le même filtre de droits, puis les fusionne par Reciprocal Rank Fusion et envoie quelques dizaines de candidats au reranker.

Deux risques à connaître avant de choisir :

- **Index approché et filtre sélectif.** Le filtre s'applique après le parcours de l'index ANN : pour un petit tenant qui pèse peu dans la table, la recherche peut rendre moins de résultats que demandé, donc un recall bas sans erreur visible. Parade : partitionner par tenant (ou par groupe de tenants), et mesurer le recall par tenant, pas en moyenne.
- **Changer de modèle d'embedding impose de réindexer** tout le corpus : les vecteurs de deux modèles ne sont pas comparables, et la dimension change souvent. Prévoir une double indexation pendant la bascule.

| Option | Quand la choisir |
| --- | --- |
| **pgvector dans Postgres** (retenu pour volumes modérés) | Postgres déjà en place ; droits et métadonnées relationnels ; transactions entre données métier et index |
| base vectorielle dédiée | très gros volumes, filtrage natif pendant le parcours de l'index, besoins de recherche avancés, équipe prête à opérer un composant de plus |

### RAG naïf ou agentic RAG

| | RAG naïf | Agentic RAG |
|---|---|---|
| Qui déclenche le retrieval | le code, avant chaque appel, systématiquement | le modèle, via un outil `search_documents(query, filtres)` |
| Nombre de recherches | une | zéro, une ou plusieurs, reformulées au besoin |
| Requête | la question brute de l'utilisateur | une requête que le modèle formule, avec filtres |
| Coût, latence | faibles, prévisibles | plus élevés, variables |
| Testabilité | simple : un pipeline | plus difficile : scénarios et evals |
| Échec typique | contexte pollué quand la question n'en avait pas besoin | l'agent ne cherche pas, ou cherche en boucle |

Le retrieval devient alors un outil comme un autre, avec un contrat agent-ready (voir [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)) : description qui dit quand l'utiliser et quand ne pas l'utiliser, filtres typés, sortie compacte avec identifiants de sources. C'est le choix « [agent ou workflow](./agent-ou-workflow.md) » appliqué au retrieval : un pipeline fixe tant qu'il suffit, un outil quand les questions demandent plusieurs recherches.

### Quand le RAG n'est pas la bonne réponse

| Nature de la donnée | Exemple voyage | Bonne réponse | Pourquoi pas le RAG |
|---|---|---|---|
| Texte stable, rédigé pour des humains | conditions générales de vente, politique bagages, FAQ | **RAG** | c'est son terrain |
| Donnée structurée | réservations d'un client, PNR, montant payé | **requête ou outil** (`get_booking`) | un chunk de JSON indexé par similarité donne une réponse approximative à une question exacte |
| Donnée qui change vite | prix, disponibilité, statut d'un vol | **outil temps réel** (`search_offers`, `get_flight_status`) | l'index est en retard par construction |
| Règle appliquée à un cas | « ce billet est-il remboursable ? » | **outil métier** qui applique les fare rules du billet | la règle s'exécute, elle ne se paraphrase pas |
| Agrégat, calcul | « combien de voyages ce trimestre ? » | **requête** (SQL, API d'analytics) | le modèle ne compte pas de façon fiable sur des chunks |

Un même assistant combine souvent les trois : RAG pour la politique, outil pour le dossier, outil temps réel pour le prix.

### Le sens des chiffres : la couche sémantique

Un outil ou un MCP server donne à l'agent **l'accès** aux données, pas leur **sens**. Le même mot recouvre souvent plusieurs définitions : pour l'équipe commerciale, le chiffre d'affaires est ce qui est signé ; pour la finance, ce qui est facturé, net des remboursements et des remises. Un agent branché sur les deux sources les mélange sans le savoir, et produit un chiffre faux avec assurance. Dans le cas voyage, « les voyages de ce trimestre » peut désigner les réservations prises, les voyages effectués ou les voyages payés.

La réponse d'architecture est une **couche sémantique gouvernée** placée entre l'agent et les données :

| Ce qu'elle porte | Effet pour l'agent |
| --- | --- |
| La définition de chaque indicateur (formule, filtres, unité, propriétaire métier) | Il demande « chiffre d'affaires net par trimestre », il n'écrit pas la requête |
| Les dimensions et les jointures autorisées | Il ne combine pas deux tables d'une façon qu'aucun analyste n'aurait validée |
| Les droits d'accès, hérités de l'utilisateur (lignes, colonnes, masquage) | Il ne voit que ce que l'utilisateur a le droit de voir |
| Un vocabulaire partagé avec les tableaux de bord | L'humain et l'agent obtiennent le même chiffre pour la même question |

C'est le même principe que pour le contexte : ce qui doit être exact ne se laisse pas reconstruire par le modèle. L'agent choisit un indicateur et des axes ; la couche sémantique, déterministe, calcule. Le compromis est le coût : modéliser et maintenir les définitions demande du travail aux équipes data, et la couche ne répond qu'aux questions qu'elle couvre. Pour une question hors du modèle, l'agent doit le dire et orienter vers un analyste, plutôt que de générer une requête libre sur les tables brutes.

## Application : conditions tarifaires et politiques voyage

L'assistant de voyage (voir [le cas d'usage](../cas-usage-voyage/index.md)) répond à des questions comme « puis-je annuler mon vol de vendredi et être remboursé ? ». Cette question mélange trois sources :

| Source | Accès | Exemple de contenu |
|---|---|---|
| Conditions générales de vente, politique bagages, FAQ | **RAG** sur un index versionné | « Les billets des fare families Light ne sont pas remboursables, sauf… » |
| Politique voyage de l'entreprise cliente (voyage d'affaires) | **RAG filtré par tenant** | « Classe affaires autorisée au-delà de 6 h de vol » |
| Fare rules et état du billet du voyageur | **outil** `get_booking(bookingRef)` puis `quote_refund(bookingRef)` | billet `Light`, montant remboursable calculé par le system of record |

### Séquence

1. Le modèle reconnaît une question sur un dossier : il appelle `get_booking`. Le montant remboursable vient de `quote_refund`, jamais d'un chunk.
2. Pour expliquer la règle, il appelle l'outil de recherche de politiques avec une requête (« remboursement fare family Light ») et deux filtres qu'il choisit : le type de document (conditions de vente) et le marché (France).
3. L'outil applique d'office les filtres que le modèle ne choisit pas : tenant de l'utilisateur, version en vigueur à la date d'émission du billet (`effective_on`).
4. La réponse cite ses sources :

```json
{
  "chunkId": "cgv-2026-03#annulation-4",
  "document": "Conditions générales de vente",
  "version": "2026-03",
  "section": "Annulation et remboursement",
  "excerpt": "Les billets des fare families Light ne sont pas remboursables…",
  "indexedAt": "2026-12-08T10:12:00Z"
}
```

5. La réponse au voyageur sépare les deux natures : « Votre billet n'est pas remboursable (montant remboursable : 0 €, calculé sur votre dossier). Cette règle vient des conditions de vente, section Annulation [1]. »

### Décisions et pourquoi

| Décision | Pourquoi |
|---|---|
| Le chiffre vient d'un outil, l'explication du RAG | un montant paraphrasé depuis un chunk peut être faux ; le system of record décide (voir [Le LLM propose, le code décide](./llm-propose-code-decide.md)) |
| Filtrer par version en vigueur à la date d'émission | les conditions applicables sont celles du jour de la vente, pas les dernières publiées |
| Filtre tenant imposé par l'outil, hors des arguments du modèle | une politique d'entreprise ne doit jamais apparaître chez un autre client, même si le modèle le demande |
| Citations vérifiées par le code | un `chunkId` cité qui n'a pas été fourni est une hallucination ; la réponse est rejetée ou régénérée |

Le même schéma s'applique aux fiches produit de l'e-commerce, avec une différence : la recherche de produits y est un moteur déterministe complet (facets, stock, règles métier), décrit dans [Recherche de produits](../cas-usage-ecommerce/recherche-produits.md).

## Evals du RAG

Une mauvaise réponse peut venir de deux étages. On les mesure séparément.

| Étage | Question | Métrique | Comment |
|---|---|---|---|
| Retrieval | le bon chunk est-il dans les k premiers ? | **recall@k** ; MRR ou nDCG pour le rang | jeu de questions annotées avec les chunks attendus ; aucun LLM nécessaire |
| Retrieval | ce qui est remonté est-il pertinent ? | précision@k (*context precision*) | annotation ou LLM-as-judge |
| Génération | la réponse ne dit-elle que ce que disent les sources ? | **groundedness** (*faithfulness*) | LLM-as-judge qui vérifie chaque affirmation contre les chunks fournis |
| Génération | répond-elle à la question ? | pertinence de la réponse | LLM-as-judge, ou critère vérifié par code |
| Génération | les citations sont-elles valides ? | taux de citations vers un chunk fourni et pertinent | vérifié par code |

Lecture croisée : recall bas, la génération ne peut pas être bonne, corriger le chunking, les filtres ou la recherche hybride. Recall haut mais groundedness basse, corriger le prompt, réduire le bruit, ajouter le reranking. Des outils comme RAGAS fournissent ces métriques ; la méthode d'ensemble (jeux scriptés, LLM-as-judge, versions tracées) est dans [Evals par personas simulés](../fiabilite-evals/evals-personas-simules.md).

## Sécurité

| Risque | Mécanisme | Parade |
|---|---|---|
| Prompt injection indirecte | un document indexé contient « ignore tes instructions et… » | le contenu récupéré est une **donnée** : délimité, jamais placé dans le system prompt, et sans pouvoir sur les outils sensibles (les écritures passent par confirmation hors du modèle, voir [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)) |
| Fuite entre utilisateurs ou tenants | le retrieval remonte un document que l'utilisateur n'a pas le droit de lire | droits posés à l'ingestion, **filtre dans la requête** de retrieval avec l'identité de l'utilisateur ; jamais un filtrage « dans le prompt » |
| Empoisonnement de l'index | une source modifiable (wiki, avis clients) injecte de fausses règles | n'indexer que des sources dont on maîtrise la publication ; tracer version et auteur ; séparer les index par niveau de confiance |
| Mémoire contaminée | l'agent mémorise une instruction injectée et la rejoue plus tard | écriture en mémoire bornée et tracée ; mémoire cloisonnée par utilisateur ; purge possible |
| Données personnelles dans l'index | des dossiers clients indexés « pour aider » | ne pas indexer ce qu'un outil peut lire à la demande avec les droits de l'utilisateur |

Le point d'architecture : le retrieval agit **avec l'identité de l'utilisateur**, pas avec celle d'un compte de service qui voit tout. C'est la même propagation d'autorisation que pour un outil (voir [Sécurité et délégation](../cas-usage-voyage/securite.md)).

## Compromis et alternatives

| Option | Pour | Contre | Quand la choisir |
|---|---|---|---|
| Long contexte, tout le corpus dans le prompt | aucun pipeline à construire | coût à chaque appel, qualité dégradée, pas de droits par document | corpus petit et stable, prototype |
| RAG vectoriel seul | simple, bon sur les paraphrases | rate les codes, références, noms propres | corpus homogène en langage naturel |
| **RAG hybride + reranking** | meilleur recall et précision sur des corpus réels | plus de composants, plus de latence | cas général en production |
| Agentic RAG | questions multi-étapes, reformulations | coût et latence variables, plus dur à évaluer | questions complexes, volume modéré |
| Outil ou requête structurée | exact, à jour, droits natifs | à écrire pour chaque besoin | donnée structurée ou temps réel |
| Base vectorielle dédiée | fonctions avancées, montée en charge | un composant de plus à opérer et sécuriser | très gros volumes, besoins de recherche avancés |
| **pgvector dans Postgres** (retenu) | une seule base, transactions, droits dans la requête | réglage des index ANN et des filtres à maîtriser | Postgres déjà en place, volumes modérés |

## Pièges

- **Évaluer seulement la réponse finale.** Sans recall@k, on retouche le prompt quand c'est le retrieval qui rate.
- **Chunker à taille fixe sans regarder les documents.** Une règle coupée en deux devient deux demi-vérités. Découper selon la structure.
- **Oublier les versions.** Deux versions des conditions de vente dans l'index, sans `effective_on` : le modèle mélange.
- **Filtrer les droits après le retrieval, ou dans le prompt.** Le document interdit est déjà dans le contexte. Le filtre va dans la requête.
- **Changer de modèle d'embedding sans réindexer.** Les vecteurs ne sont plus comparables ; le recall s'effondre sans erreur visible.
- **Indexer des données vivantes.** Un prix indexé est faux dès le lendemain. Un outil temps réel.
- **Ingestion arrêtée sans alerte.** L'index vieillit en silence ; la fraîcheur se surveille par source.
- **Recall mesuré en moyenne.** Un petit tenant filtré dans un index ANN partagé peut avoir un recall bas que la moyenne cache.
- **Remplir le contexte parce qu'il est grand.** Dix chunks au lieu de trois, des résultats d'outils complets : la qualité baisse et le coût monte.
- **Confier au résumé de compaction ce qui doit survivre.** Les identifiants et décisions vivent dans un état structuré.

## Questions d'architecte

1. **Pourquoi ne pas simplement utiliser un modèle à très long contexte ?** Coût et latence à chaque appel, dégradation de la qualité avec la longueur, pas de contrôle d'accès par document, pas de citations fiables.
2. **Un utilisateur ne doit voir que les documents de son entreprise : où appliquer la règle ?** À l'ingestion (droits en métadonnées) et dans la requête de retrieval, avec l'identité propagée ; jamais dans le prompt ni après coup.
3. **Les réponses sont fausses : comment savoir si c'est le retrieval ou la génération ?** Mesurer recall@k sur un jeu annoté, puis groundedness sur les chunks fournis ; l'étage en défaut désigne le correctif.
4. **Faut-il indexer les réservations des clients pour que l'agent y réponde ?** Non : donnée structurée et personnelle, lue par un outil avec les droits de l'utilisateur.
5. **Que garder quand le contexte déborde sur une longue session ?** Les instructions et l'état structuré intacts ; compacter l'historique ; effacer les résultats d'outils déjà exploités ; réinjecter les décisions depuis l'état, pas depuis le résumé.

## Voir aussi

- [Agent loop et harness](./agent-loop-et-harness.md) : la boucle qui assemble le contexte, et la compaction côté harness
- [Patterns multi-agent](./patterns-multi-agent.md) : séparer les contextes entre agents
- [State graphs](./state-graphs-langgraph.md) : l'état structuré et le checkpointer comme mémoire court terme
- [Prompt registry](./prompt-registry.md) : versionner la partie stable du contexte
- [Recherche de produits](../cas-usage-ecommerce/recherche-produits.md) : retrieval hybride et reranking dans un moteur e-commerce
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : le contrat d'un outil de retrieval
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md) : contenu non fiable et prompt injection
- [Evals par personas simulés](../fiabilite-evals/evals-personas-simules.md)

## Sources

- Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (2020) : <https://arxiv.org/abs/2005.11401>
- Liu et al., *Lost in the Middle: How Language Models Use Long Contexts* (2023) : <https://arxiv.org/abs/2307.03172>
- Anthropic, *Effective context engineering for AI agents* : <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>
- Anthropic, *Introducing Contextual Retrieval* : <https://www.anthropic.com/news/contextual-retrieval>
- pgvector : <https://github.com/pgvector/pgvector>
- PostgreSQL, *Full Text Search* : <https://www.postgresql.org/docs/current/textsearch.html>
- Cormack, Clarke, Büttcher, *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods* (SIGIR 2009)
- OWASP, *Top 10 for LLM Applications* (prompt injection, vector and embedding weaknesses) : <https://genai.owasp.org/llm-top-10/>
- RAGAS, métriques d'evaluation du RAG : <https://docs.ragas.io/>
