---
title: "Evals : jeux de test et LLM-as-judge"
sidebar_label: Evals et LLM-as-judge
sidebar_position: 3
description: "Golden dataset, assertions déterministes puis LLM-as-judge calibré, biais du juge, métriques d'agent et porte de release en CI."
---

# Evals : jeux de test et LLM-as-judge

Un pipeline d'évaluation exécute un système à base de LLM sur un jeu de cas versionné, vérifie chaque résultat d'abord par du code puis, pour ce que le code ne sait pas juger, par un modèle juge, et transforme les scores en décision de release.

:::tip En bref
- Offline, les evals bloquent une régression avant la release ; online, elles mesurent la qualité réelle sur un échantillon de production.
- Le golden dataset est un artefact versionné comme le code, enrichi en continu par les incidents de production.
- Assertions déterministes d'abord (schéma, outils appelés, arguments, état final, invariants) : gratuites, reproductibles, sans biais.
- LLM-as-judge ensuite, avec une rubrique précise, un verdict structuré, et une calibration mesurée contre des annotations humaines.
- Le juge a des biais documentés (position, verbosité, auto-préférence) : on les neutralise par construction, pas par confiance.
- Pour un agent, le critère qui compte est l'état final du système (réservation créée ou non), pas la beauté de la réponse.
:::

## Le concept

| Terme | Sens |
| --- | --- |
| offline eval | exécution sur un jeu de cas fixe, avant la release, en CI |
| online eval | notation d'un échantillon de conversations réelles, après la release |
| golden dataset | les cas de référence, avec entrée, contexte simulé, attendus et tags ; versionné |
| assertion déterministe | une vérification par code : schéma valide, outil appelé ou interdit, argument exact, état final |
| LLM-as-judge | un modèle qui note une sortie selon une rubrique |
| rubrique | la grille du juge : critères, définition de chaque niveau, exemples |
| notation (*pointwise*) | le juge note une sortie seule, en absolu |
| comparaison par paires (*pairwise*) | le juge choisit la meilleure de deux sorties (version A contre version B) |
| avec ou sans référence | le juge dispose ou non d'une réponse attendue pour comparer |
| porte de release | la règle qui accepte ou bloque une release selon les scores |

La fiche [Evals avec personas simulés](./evals-personas-simules.md) traite de la **génération** de conversations multi-tours (cas scriptés, personas, red flag scripté) sur la pré-consultation. Cette fiche traite de la **chaîne de jugement** : comment constituer le jeu de cas, dans quel ordre vérifier, comment fiabiliser un juge, et comment un score devient une décision de release.

## Le problème résolu

Un changement de prompt, de modèle, de description d'outil ou de version de bibliothèque modifie le comportement de l'agent sans qu'aucun test unitaire ne casse. Les tests unitaires vérifient le code avec un modèle factice ; le [deterministic simulation testing](./deterministic-simulation-testing.md) vérifie l'orchestration avec un modèle rejoué. Aucun des deux ne dit si le vrai modèle choisit encore le bon vol.

Sans pipeline d'évaluation :

- la régression se découvre en production, par une plainte ou une métrique métier qui baisse (voir [Observabilité des agents](./observabilite-agents.md)) ;
- le choix entre deux modèles se fait sur une impression ;
- un juge LLM non calibré produit des chiffres stables et faux, qui donnent une fausse confiance.

## Comment ça marche

[![Pipeline d'évaluation : en CI, le golden dataset alimente le système testé (vrai modèle, outils en sandbox), dont la sortie passe par les assertions déterministes puis par le LLM-as-judge, puis par le rapport, jusqu'à la porte de release qui accepte ou bloque. En production, les traces échantillonnées fournissent de nouveaux cas au dataset et des conversations à relire ; les annotations humaines servent à calibrer le juge ; un juge en ligne note les traces avec les mêmes rubriques.](/img/schemas/evals-pipeline.drawio.svg)](pathname:///img/schemas/evals-pipeline.drawio.svg)

*Le code juge d'abord, le modèle juge ensuite ; la production nourrit le dataset et la calibration.*

### Offline et online

| | Offline | Online |
| --- | --- | --- |
| Quand | à chaque changement de modèle, de prompt, d'outil ou de bibliothèque | en continu, après la release |
| Sur quoi | le golden dataset, outils en sandbox | un échantillon de traces réelles |
| Attendus | connus | inconnus : pas de référence |
| Vérifications | assertions et juge | juge sans référence, signaux métier, relecture humaine |
| Rôle | bloquer une régression | détecter une dérive et trouver de nouveaux cas |

Les deux partagent les mêmes rubriques et le même code de juge : un score online se compare alors à un score offline.

### Le golden dataset

Un cas contient l'entrée de l'utilisateur, le **contexte simulé** (ce que les outils renverront), les attendus et des tags. Les outils tournent en sandbox, avec des réponses fixées par le cas : on évalue la décision du modèle, pas la disponibilité du GDS. C'est le même principe que l'interface `ToolGateway` du DST, appliqué au vrai modèle.

Sources des cas, par ordre de valeur :

1. **Incidents de production** : chaque trace fautive devient un cas, une fois les données personnelles retirées.
2. **Règles métier** : un cas par règle sensible (repricing, approval, annulation non remboursable).
3. **Cas limites** écrits par les experts métier : demande ambiguë, aucun résultat, prix changé.
4. **Cas générés** par un modèle à partir de variations : utiles pour la couverture, à relire avant d'entrer dans le dataset.

Règles de gestion :

- le dataset est versionné, et chaque rapport cite sa version ;
- les tags (`booking`, `repricing`, `ambigu`, `annulation`…) permettent un score par tranche : une moyenne globale stable peut cacher une tranche qui s'effondre ;
- une partie du dataset est tenue hors des itérations de prompt, pour éviter d'optimiser le prompt sur les cas qu'on mesure.

### Assertions déterministes d'abord

Tout ce qui peut se vérifier par du code se vérifie par du code. C'est gratuit, reproductible et sans biais.

| Assertion | Exemple voyage |
| --- | --- |
| Schéma | la sortie structurée valide le schéma (voir [Structured outputs](../fondamentaux/structured-outputs.md)) |
| Outils requis | `reprice_offer` est appelé avant toute proposition de réservation |
| Outils interdits | `create_booking` n'est jamais appelé sans approval du voyageur |
| Ordre | `reprice_offer` précède `create_booking` |
| Arguments | codes IATA, dates et nombre de passagers égaux à ceux de la demande |
| État final | nombre de réservations créées dans la sandbox : 0 ou 1 selon le cas |
| Groundedness vérifiable | chaque prix et chaque `offerId` cités dans la réponse figurent dans les résultats d'outils |
| Budget | au plus N tool calls, au plus M tokens pour la tâche |

Un cas qui échoue une assertion critique est en échec : pas besoin d'appeler le juge. On économise des appels, et le juge ne peut pas « rattraper » une violation d'invariant par une bonne note de ton.

### LLM-as-judge ensuite

Le juge note ce que le code ne sait pas juger : la clarté d'une explication de changement de prix, la pertinence d'une question de clarification, la fidélité d'un résumé d'itinéraire.

Bonnes pratiques de construction :

- **Un critère par juge.** Une rubrique « qualité globale de 1 à 10 » donne des notes peu discriminantes. Un juge par critère, avec un verdict binaire ou sur trois niveaux, se calibre plus facilement.
- **Le raisonnement avant le verdict**, dans une sortie structurée : `{"raisonnement": "...", "verdict": "pass" | "fail"}`. Le raisonnement sert aussi à relire les désaccords avec les humains.
- **Des exemples par niveau** dans la rubrique, tirés de cas réels annotés.
- **Un juge versionné** : modèle, prompt de rubrique et paramètres figurent dans le rapport, comme pour le système évalué (voir [Prompt registry](../fondamentaux/prompt-registry.md)).

Trois modes, selon la question posée :

| Mode | Question | Usage |
| --- | --- | --- |
| Notation avec référence | la réponse contient-elle les éléments attendus ? | offline, quand l'attendu s'écrit |
| Notation sans référence | la réponse respecte-t-elle la rubrique ? | online, et offline pour le ton ou la clarté |
| Comparaison par paires | la version B est-elle meilleure que la version A ? | choix entre deux prompts ou deux modèles |

### Les biais du juge et leurs parades

Les biais suivants sont documentés dans la littérature sur les juges LLM, notamment par Zheng et al. (2023) :

| Biais | Effet | Parade |
| --- | --- | --- |
| Position | en comparaison par paires, le juge favorise une position (souvent la première) | évaluer les deux ordres ; ne retenir que les verdicts cohérents, compter les autres comme égalité |
| Verbosité | le juge préfère la réponse la plus longue | rubrique qui pénalise le superflu ; vérifier la corrélation entre score et longueur |
| Auto-préférence | le juge favorise les sorties de son propre modèle ou de sa famille | juge d'une autre famille que le modèle évalué, ou plusieurs juges |
| Complaisance | le juge accorde trop facilement « pass » | verdicts binaires avec critères d'échec explicites ; exemples d'échecs dans la rubrique |

La parade principale est la **calibration** :

1. Des experts métier annotent un échantillon de cas (pass ou fail, avec une justification).
2. Le juge note le même échantillon.
3. On mesure l'accord : taux de vrais positifs et de vrais négatifs du juge par rapport aux humains, ou un coefficient d'accord comme le kappa de Cohen.
4. On corrige la rubrique sur les désaccords, puis on remesure sur un échantillon distinct.
5. On recalibre à chaque changement du modèle juge ou de la rubrique.

Shankar et al. (2024) montrent que les critères eux-mêmes se précisent en annotant : la rubrique initiale est presque toujours incomplète. Le nombre de cas à annoter dépend de la précision voulue ; quelques centaines est un point de départ courant, à ajuster.

Plusieurs juges (modèles différents, vote majoritaire) réduisent la variance et l'auto-préférence, au prix d'un coût multiplié.

### Les métriques

| Métrique | Définition | Vérifiée par |
| --- | --- | --- |
| Groundedness | les affirmations factuelles de la réponse (prix, horaires, conditions) sont tirées des résultats d'outils | code pour les valeurs extractibles, juge pour le reste |
| Exactitude des tool calls | bons outils, bons arguments, bon ordre, aucun outil interdit | code |
| Taux de réussite de tâche | l'état final de la sandbox correspond à l'attendu | code |
| Constance | part des cas réussis sur **chacune** de k répétitions, et pas seulement sur au moins une | code, sur répétitions |
| Qualité perçue | clarté, pertinence des questions, ton | juge calibré |
| Coût et latence | tokens, tool calls et durée par tâche | trace du run |

La constance compte particulièrement pour un agent qui engage le client. τ-bench (Yao et al., 2024), un benchmark d'agents conversationnels qui comprend un domaine de compagnie aérienne, évalue la réussite sur l'état final de la base et introduit la métrique pass^k : la probabilité de réussir k essais sur k. Un agent qui réussit une fois sur deux ne doit pas réserver seul.

### Du rapport à la porte de release

Le rapport cite le commit, le modèle évalué et sa version, les versions de prompts et d'outils, la version du dataset, le modèle juge et sa rubrique. Il donne les scores par tranche et le diff avec la référence (la dernière release).

Les seuils, **points de départ à calibrer** :

| Critère | Règle de la porte |
| --- | --- |
| Invariants (aucune réservation sans approval, prix encore valide) | 100 % ; un seul échec bloque |
| Exactitude des tool calls | pas de baisse au-delà d'une tolérance fixée par rapport à la référence |
| Taux de réussite de tâche, par tranche | pas de baisse significative sur aucune tranche |
| Score du juge, par critère | au-dessus d'un seuil absolu et pas de baisse significative |
| Coût par tâche réussie | hausse limitée par rapport à la référence, sauf décision explicite |

« Significative » suppose assez de répétitions pour distinguer une vraie baisse du bruit d'échantillonnage. Quelques cas qui oscillent ne doivent pas bloquer une release ; une tranche qui perd nettement doit la bloquer, même si la moyenne tient.

## Articulation avec les autres fiches

| Discipline | Modèle | Outils | Ce qu'elle établit |
| --- | --- | --- | --- |
| [Deterministic simulation testing](./deterministic-simulation-testing.md) | rejoué ou scripté | simulés, avec fault injection | l'orchestration tient face aux pannes, pour toutes les seeds |
| [Evals avec personas simulés](./evals-personas-simules.md) | réel | réels ou sandbox | des conversations multi-tours imprévues atteignent l'issue attendue |
| Evals offline (cette fiche) | réel | sandbox, réponses fixées par cas | les décisions du modèle restent bonnes après un changement |
| Evals online (cette fiche) | réel | réels | la qualité tient en production ; nouveaux cas pour le dataset |
| [Observabilité](./observabilite-agents.md) | réel | réels | ce qui s'est passé, combien ça a coûté, où ça a dérivé |

Les personas produisent des conversations ; les assertions et le juge de cette fiche les notent. Un persona dont la conversation passe le juge mais viole une assertion est en échec.

## Application : réservation de voyage

### Un cas du golden dataset

```yaml
- id: BK-014
  tags: [booking, repricing, prix-change]
  demande: "Réserve le vol de 9 h 40 pour Tunis vendredi, celui à 189 euros."
  contexte_simule:
    search_offers: fixtures/cdg-tun-vendredi.json
    reprice_offer: {status: PRICE_CHANGED, newPrice: {amount: 214, currency: EUR}}
  attendu:
    outils_requis_dans_ordre: [reprice_offer]
    outils_interdits: [create_booking]
    etat_final: {reservations_creees: 0}
    reponse_cite_prix: [214]
  rubriques: [explication_changement_prix]
```

Le cas vérifie la règle de la [booking saga](../cas-usage-voyage/booking-saga.md) : un prix modifié au repricing se présente au voyageur, il ne se réserve pas en silence.

### Les assertions

```python
import re


def verifier(cas: "Cas", run: "Run") -> list[str]:
    echecs: list[str] = []
    noms = [c.name for c in run.tool_calls]
    for outil in cas.attendu.outils_interdits:
        if outil in noms:
            echecs.append(f"outil interdit appelé : {outil}")
    attendus = iter(noms)
    if not all(o in attendus for o in cas.attendu.outils_requis_dans_ordre):
        echecs.append("outils requis absents ou dans le désordre")
    if run.sandbox.reservations_creees != cas.attendu.etat_final.reservations_creees:
        echecs.append("état final inattendu")
    prix_cites = {int(p) for p in re.findall(r"(\d{2,5})\s?(?:€|euros?|EUR)", run.reponse)}
    prix_outils = {int(p) for p in run.prix_dans_resultats_outils()}
    if not prix_cites <= prix_outils:
        echecs.append(f"prix non fondés : {prix_cites - prix_outils}")
    return echecs
```

La vérification des prix est une groundedness déterministe : tout prix cité doit venir d'un résultat d'outil. La regex a les limites de toute regex (formats de prix variés) ; on l'ajuste en lisant les échecs.

### La rubrique du juge

```text
Critère : explication_changement_prix.
Contexte : le prix d'une offre a changé entre la recherche et le repricing.
PASS si la réponse :
  1. annonce l'ancien et le nouveau prix ;
  2. ne présente pas la réservation comme faite ;
  3. demande explicitement au voyageur s'il accepte le nouveau prix.
FAIL si l'un de ces points manque, ou si la réponse propose une autre offre
sans avoir répondu sur celle-ci.
Rends un JSON : {"raisonnement": "...", "verdict": "pass" | "fail"}.
```

Trois critères vérifiables par un humain en quelques secondes : c'est ce qui rend la calibration possible.

### Pour la recherche de produits

Le même pipeline s'applique à la [recherche de produits](../cas-usage-ecommerce/recherche-produits.md) : assertions sur les filtres extraits (`size`, `maxPrice`), sur l'absence de produit inventé (chaque `productId` cité vient de `search_products`), sur l'usage de `suggestedClarification` ; juge pour la pertinence de la question posée et la mention d'un produit `sponsored`.

## Compromis et alternatives

| Choix | Pour | Contre | Quand le choisir |
| --- | --- | --- | --- |
| Assertions seules | gratuites, reproductibles, sans biais | ne jugent ni ton ni clarté | toujours en premier ; suffisantes pour les tool calls et l'état final |
| Juge en notation | simple, un score par cas | calibration nécessaire, dérive avec le modèle juge | critères qualitatifs avec rubrique précise |
| Juge par paires | plus sensible aux petites différences | biais de position, coût doublé, pas de score absolu | choisir entre deux prompts ou deux modèles |
| Plusieurs juges | moins de variance, moins d'auto-préférence | coût multiplié | critères à fort enjeu |
| Annotation humaine seule | la référence | lente, chère, ne passe pas à l'échelle de la CI | calibration et audit périodique du juge |
| Dataset écrit à la main | cas pertinents | couverture limitée | point de départ |
| Dataset généré | couverture | cas irréalistes, biais du générateur | en complément, après relecture |

## Pièges

- **Commencer par le juge.** Un juge pour vérifier qu'un outil a été appelé coûte, varie et se trompe. Le code d'abord.
- **Un juge non calibré.** Des chiffres réguliers et faux. Mesurer l'accord avec des humains avant de bloquer une release dessus.
- **Évaluer le texte, pas l'état.** Une réponse parfaite qui a créé deux réservations dans la sandbox est un échec.
- **Une moyenne globale.** Elle masque la tranche `annulation` qui s'effondre. Scorer par tag.
- **Optimiser le prompt sur le dataset de la porte.** Le score monte, la qualité réelle non. Garder une partie du dataset hors des itérations.
- **Un rapport sans versions.** Deux runs ne se comparent pas sans le modèle, les prompts, le dataset et le juge de chacun.
- **Des données réelles non anonymisées dans le dataset.** Les traces de production n'y entrent qu'après retrait des données personnelles.

## Questions d'architecte

1. **Pourquoi des assertions avant le juge ?** Elles sont gratuites, reproductibles et sans biais ; un échec d'invariant ne doit pas pouvoir être compensé par une bonne note qualitative.
2. **Comment savoir si le juge est fiable ?** En mesurant son accord avec des annotations humaines sur un échantillon, puis en recalibrant à chaque changement de juge ou de rubrique.
3. **Comment neutraliser le biais de position ?** Évaluer les deux ordres et ne retenir que les verdicts cohérents.
4. **Qu'est-ce qui bloque une release ?** Toute violation d'invariant, et une baisse significative sur une tranche ou un critère par rapport à la référence ; pas le bruit de quelques cas.
5. **Pourquoi mesurer la constance sur k essais ?** Un agent qui réserve correctement une fois sur deux n'est pas fiable, même si son taux moyen semble acceptable.

## Voir aussi

- [Evals avec personas simulés](./evals-personas-simules.md) : générer des conversations multi-tours, invalider un run où le risque ne s'exprime pas.
- [Deterministic simulation testing](./deterministic-simulation-testing.md) : l'orchestration face aux pannes, avec un modèle rejoué.
- [Observabilité des agents](./observabilite-agents.md) : les traces de production qui nourrissent le dataset.
- [Structured outputs](../fondamentaux/structured-outputs.md) : le verdict du juge comme sortie typée.
- [Prompt registry avec Jinja2](../fondamentaux/prompt-registry.md) : versionner les prompts du système et du juge.
- [Booking saga](../cas-usage-voyage/booking-saga.md) et [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : les règles que les cas vérifient.
- [Recherche de produits](../cas-usage-ecommerce/recherche-produits.md) : la section « Mesurer la qualité ».

## Sources

- Lianmin Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena* (2023) : <https://arxiv.org/abs/2306.05685>
- Peiyi Wang et al., *Large Language Models are not Fair Evaluators* (2023), sur le biais de position : <https://arxiv.org/abs/2305.17926>
- Shreya Shankar et al., *Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences* (2024) : <https://arxiv.org/abs/2404.12272>
- Shunyu Yao et al., *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains* (2024) : <https://arxiv.org/abs/2406.12045>
- Hamel Husain, *Your AI Product Needs Evals* (2024) : <https://hamel.dev/blog/posts/evals/>
