---
title: arc42
sidebar_label: arc42
sidebar_position: 1
description: "arc42, un modèle de document d'architecture en douze sections : le rôle de chaque section, comment s'en servir sans se noyer, la documentation comme du code, sa place à côté de C4 et TOGAF, et son application à un système agentique."
---

# arc42

arc42 est un **modèle de document d'architecture** en douze sections, chacune répondant à une question précise. Il dit **quoi** documenter sur une architecture et **où** le ranger. Il ne prescrit ni méthode de conception, ni notation, ni outil : c'est un plan, pas une méthode.

:::tip En bref
- arc42 est une armoire à douze tiroirs : chaque type d'information a sa place, on ne remplit que les tiroirs utiles, et on sait toujours où chercher.
- C'est une liste de contrôle, pas un formulaire. Une section marquée « sans objet, parce que… » vaut mieux qu'une page creuse.
- Les sections les plus rentables : contexte (3), stratégie (4), décisions (9), qualité (10).
- Il se combine avec C4 (schémas), les ADR (décisions), DDD (glossaire, découpage) et, en amont, les principes d'entreprise issus de TOGAF.
- Sa vraie valeur est la traçabilité : une exigence se suit jusqu'à une décision, un risque et une preuve.
- Pour un système agentique, aucune section nouvelle n'est nécessaire, mais il faut l'enrichir : invariants et leur garant, modes d'échec de chaque appel au modèle, statut des affirmations.
:::

## Le concept

arc42 a été créé par Gernot Starke et Peter Hruschka et publié en 2005. Le modèle est open source, libre d'usage, très répandu dans les pays germanophones et de plus en plus ailleurs. Une version française existe.

La structure en douze sections n'a pas bougé depuis plus de dix ans. Les versions récentes (9.x) ont surtout précisé la section sur la qualité, qui s'appuie sur la norme ISO 25010:2023 et sur le modèle de qualité Q42 du projet.

Le modèle est volontairement neutre : il ne dit ni comment dessiner, ni comment décider, ni quel outil utiliser. Il délègue volontiers : [C4](./c4.md) pour les schémas des sections 3, 5 et 6, les [ADR](./adr.md) pour la section 9, le [DDD stratégique](./ddd-strategique.md) pour le glossaire et le découpage en contextes.

## Le problème qu'il résout

Sans plan type, chaque projet invente son plan, et un dossier d'architecture souffre de trois maux.

- **Les oublis.** On décrit longuement les composants et on oublie les contraintes réglementaires, l'exploitation, les exigences de qualité ou les risques, parce qu'aucune section ne les réclame. Le comité d'architecture les découvre en réunion.
- **Le mélange des niveaux.** Le pourquoi (objectifs), le quoi (briques) et le comment (scénarios) se retrouvent dans le même paragraphe. Le lecteur ne sait pas où trouver les décisions.
- **L'absence de traçabilité.** Une exigence non fonctionnelle (« aucun événement de domaine perdu ») n'est reliée ni à une décision, ni à une mesure, ni à un risque. On ne sait pas si elle est tenue, ni par quoi.

arc42 y répond par trois choses :

- **un emplacement pour chaque information**, donc moins d'oublis : chaque section est une question à laquelle le dossier répond, ou dit explicitement pourquoi il n'y répond pas. Le silence devient un choix visible ;
- **un plan connu**, donc un lecteur qui passe d'un projet à l'autre s'y retrouve ;
- **une approche pragmatique** : le modèle est conçu pour être allégé, pas rempli intégralement.

## Les douze sections

Les sections vont du plus général au plus détaillé et se regroupent en trois familles.

[![Les douze sections arc42 réparties en trois familles : exigences et cadre (1 à 3), solution et structures (4 à 8), décisions, qualité et risques (9 à 12)](/img/schemas/fond-arc42-sections.drawio.svg)](pathname:///img/schemas/fond-arc42-sections.drawio.svg)

*Les douze sections, du cadre vers la solution puis vers les décisions, la qualité et les risques.*

| # | Section arc42 | Question |
| --- | --- | --- |
| 1 | Introduction et objectifs | Pourquoi ce système, pour qui, avec quels objectifs de qualité ? |
| 2 | Contraintes | Qu'est-ce qui est imposé (réglementaire, technique, organisationnel) ? |
| 3 | Contexte et périmètre | Avec qui le système échange-t-il ? |
| 4 | Stratégie de solution | Quelles sont les quelques idées fondatrices ? |
| 5 | Vue en briques (*building blocks*) | De quoi le système est-il fait, par niveaux de zoom ? |
| 6 | Vue d'exécution (*runtime*) | Comment les briques collaborent sur les scénarios importants ? |
| 7 | Vue de déploiement | Sur quelle infrastructure tourne chaque brique ? |
| 8 | Concepts transverses | Quelles règles valent partout (sécurité, données, erreurs) ? |
| 9 | Décisions d'architecture | Qu'a-t-on décidé, et pourquoi ? |
| 10 | Exigences de qualité | Comment mesure-t-on « bien » ? |
| 11 | Risques et dette technique | Qu'est-ce qui peut mal tourner ? |
| 12 | Glossaire | Que veulent dire les mots ? |

Les exemples ci-dessous portent sur le [cas d'usage voyage](../cas-usage-voyage/index.md) : une plateforme de réservation exposée à des assistants IA.

### 1 · Introduction et objectifs

Ce qui pousse le système à exister. Trois sous-parties :

- **les exigences essentielles**, résumées : les quelques cas d'usage qui comptent vraiment ;
- **les trois à cinq objectifs de qualité principaux**, classés par priorité : c'est la contribution la plus importante de la section, parce qu'ils orientent toutes les décisions ;
- **les parties prenantes**, avec ce qu'elles attendent de l'architecture.

*Exemple voyage :* objectifs de qualité dans l'ordre : 1. exactitude des prix et des réservations, 2. sécurité des données des voyageurs, 3. traçabilité des actions des agents, 4. temps de réponse de la recherche, 5. coût par réservation.

### 2 · Contraintes

Tout ce qui limite la liberté de l'architecte et qu'il ne peut pas négocier : techniques (langage imposé, hébergement en Europe), organisationnelles (budget, équipe, délais), réglementaires (RGPD, PCI DSS pour le paiement), conventions (standards de l'entreprise).

C'est ici que remontent les **principes d'architecture d'entreprise** issus de [TOGAF](togaf.md). Un projet qui ignore cette section découvre les contraintes en revue de conformité.

### 3 · Contexte et périmètre

Ce qui est dedans et ce qui est dehors. Deux vues :

- **le contexte métier** : avec qui le système échange, et quoi ;
- **le contexte technique** : par quels canaux et protocoles.

Le [diagramme de contexte C4](c4.md) s'y place naturellement, accompagné d'un tableau des interfaces.

| Partenaire | Entrée | Sortie | Canal |
|---|---|---|---|
| Assistant IA externe | Demandes de recherche, de réservation | Offres, prix, références | MCP sur HTTPS, OAuth2 |
| GDS et compagnies | Offres, disponibilités | Requêtes de tarification, ordres de réservation | NDC (XML), EDIFACT |
| Prestataire de paiement | Résultat d'autorisation | Demande de paiement | API REST |

### 4 · Stratégie de solution

Un résumé court des **décisions fondamentales** : technologies principales, découpage de haut niveau, approches retenues pour atteindre les objectifs de qualité. Une demi-page suffit.

Le format le plus efficace est un tableau qui relie chaque objectif de qualité à l'approche choisie :

| Objectif de qualité | Approche |
|---|---|
| Exactitude des prix | L'agent ne calcule jamais un prix : il appelle la tarification et reçoit une durée de validité |
| Sécurité des données | Token délégué limité au voyageur, données personnelles masquées dans les traces |
| Traçabilité | Chaque tool call est journalisé avec l'identité de l'agent et du voyageur |
| Temps de réponse | Cache des offres, recherche asynchrone pour les itinéraires complexes |

### 5 · Vue en briques

La **structure statique** : comment le système se décompose. On procède par niveaux, comme un zoom :

- **niveau 1** : les grandes briques du système (c'est le diagramme de containers C4) ;
- **niveau 2** : l'intérieur des briques qui le méritent (diagrammes de components C4) ;
- chaque brique est décrite comme une **boîte noire** (responsabilité, interfaces) puis, si besoin, comme une **boîte blanche** (son contenu).

C'est la section la plus volumineuse, et la seule où C4 et arc42 se recouvrent vraiment.

### 6 · Vue d'exécution

Le **comportement** : comment les briques collaborent dans les scénarios importants. On n'en documente que quelques-uns : les parcours critiques, les cas d'erreur difficiles, le démarrage.

Format : un diagramme de séquence ou un diagramme dynamique C4, plus quelques lignes d'explication. *Exemple voyage :* réservation par un agent avec confirmation du voyageur ; expiration d'un prix entre la recherche et la réservation.

### 7 · Vue de déploiement

L'**infrastructure** : où tournent les briques, sur quels environnements, avec quelle topologie. Clusters, régions, réseaux, environnements (développement, recette, production), et le placement de chaque container.

### 8 · Concepts transverses

Les sujets qui touchent **plusieurs briques à la fois** et qu'on ne veut pas répéter partout. C'est souvent la section la plus précieuse, parce qu'elle explique comment l'équipe a décidé de travailler.

Exemples typiques : modèle de domaine, sécurité et autorisation, gestion des erreurs, logs et observabilité, persistance, transactions, internationalisation, tests.

### 9 · Décisions d'architecture

Les décisions **importantes, coûteuses ou risquées**, avec leur justification. Le format de référence est l'[ADR](./adr.md) (*Architecture Decision Record*) : contexte, options envisagées, décision, conséquences.

Une bonne pratique consiste à garder les ADR dans des fichiers séparés, versionnés, et à n'en faire qu'un index dans cette section. La section 4 résume les idées fondatrices ; la section 9 garde la trace argumentée de chaque décision.

### 10 · Exigences de qualité

Les objectifs de qualité de la section 1, rendus **mesurables**. La version 9 sépare deux parties :

- **vue d'ensemble** : un arbre de qualité, qui classe les attributs (performance, sécurité, maintenabilité…) ;
- **scénarios de qualité** : chacun décrit un **stimulus**, un **contexte** et une **réponse mesurable**.

| Attribut | Scénario |
|---|---|
| Performance | Quand 200 assistants lancent une recherche en même temps, 95 % des réponses arrivent en moins de 3 s |
| Sécurité | Quand un agent tente de lire la réservation d'un autre voyageur, la requête est refusée et l'incident journalisé |
| Exactitude | Quand un prix expire avant la confirmation, la réservation est bloquée et un nouveau prix est proposé |
| Évolutivité | Quand on change de fournisseur de modèle, aucun service métier n'est modifié |

Un objectif comme « le système doit être rapide » n'est pas testable. Un scénario l'est.

### 11 · Risques et dette technique

Les problèmes connus, classés par priorité, avec les mesures prévues. C'est la section que le management lit en premier, et celle que les équipes osent le moins écrire. Elle est pourtant un signe de maturité.

*Exemples voyage :* dépendance à un seul fournisseur de modèle ; cache de prix rafraîchi par un batch horaire ; aucune évaluation automatique des réponses de l'agent avant mise en production.

### 12 · Glossaire

Les termes métier et techniques, avec leur définition. Dans le voyage : PNR, NDC, servicing, look-to-book. Dans l'agentique : outil, harness, guardrail, LLM-as-judge. Un glossaire évite des réunions entières de malentendus.

## Comment s'en servir sans se noyer

Les auteurs mettent eux-mêmes en garde contre les « zombies du modèle » : prendre arc42 pour un formulaire et remplir chaque case. Quelques règles pratiques :

| Règle | En pratique |
|---|---|
| **Adapter la profondeur au projet** | Un petit service : sections 1, 3, 4, 5, 9. Un système critique : les douze |
| **Commencer par les sections qui ont le plus de valeur** | Contexte (3), stratégie (4), décisions (9), qualité (10). Puis compléter |
| **Laisser les sections vides visibles** | « Sans objet pour ce projet, parce que… » vaut mieux qu'une section supprimée : le lecteur sait qu'on y a pensé |
| **Préférer les schémas et les tableaux à la prose** | Un tableau d'interfaces se relit en 30 secondes |
| **Écrire pour un lecteur précis** | Un nouveau développeur, un auditeur, l'exploitation. Pas pour soi |
| **Mettre à jour en continu** | Le dossier évolue avec le code, pas à la fin du projet |

Le volume visé par les auteurs est souvent de **quelques dizaines de pages**, pas de centaines.

## La documentation comme du code

arc42 est publié en formats texte (AsciiDoc, Markdown) et se prête bien à l'approche *docs-as-code*. Le principe : traiter le dossier d'architecture avec la même discipline que le code.

| Principe | Effet | Pourquoi |
|---|---|---|
| Le dossier vit dans le dépôt, à côté du code | Une version du dossier par version du système | On sait quelle architecture correspond à quel livrable |
| Les modifications passent par une revue | Une décision d'architecture est relue comme un changement de code | Le dossier ne dérive pas en silence |
| Les diagrammes sont décrits en texte | Un diff lisible, pas un binaire réexporté à la main | Les schémas restent cohérents avec les tableaux |
| La publication est automatique | Le site ou le wiki est toujours à jour | Personne ne maintient deux copies |
| Les ADR sont des fichiers séparés, indexés en section 9 | Une décision par fichier, un historique propre | On retrouve qui a décidé quoi, et quand |

Les outils sont une option, pas le sujet : générateur de site statique (celui de ce blog en est un), chaîne de publication AsciiDoc qui sait aussi pousser vers un wiki d'entreprise, diagrammes en texte (Structurizr, PlantUML, Mermaid). Le choix se fait sur ce que l'équipe sait déjà relire et publier.

## arc42, C4, TOGAF : qui fait quoi

Les trois sont souvent cités ensemble. Ils ne jouent pas au même niveau.

| | TOGAF | arc42 | C4 |
|---|---|---|---|
| Nature | Méthode et cadre d'architecture d'entreprise | Modèle de document | Méthode de diagrammes |
| Périmètre | L'entreprise, plusieurs années | Un système | Un système, ou un paysage |
| Répond à | Comment conduire la transformation du SI ? | Où ranger chaque information sur une architecture ? | Comment dessiner une architecture à chaque niveau ? |
| Livrable | Vision, cible, feuille de route, gouvernance | Un dossier d'architecture | Des diagrammes |
| Utilisateur principal | Architecte d'entreprise | Architecte solution, équipe | Architecte solution, développeurs |

La combinaison la plus courante pour un architecte solution :

[![TOGAF alimente la section 2 du dossier arc42, les diagrammes C4 remplissent les sections 3, 5, 6 et 7, les ADR la section 9](/img/schemas/fond-arc42-combinaison.drawio.svg)](pathname:///img/schemas/fond-arc42-combinaison.drawio.svg)

*Chaque source alimente des sections précises du dossier arc42.*

## Et pour l'IA agentique ?

arc42 n'a besoin d'aucune section nouvelle pour un système à base d'agents, mais certaines prennent plus de poids.

| Section | Ce qu'un système agentique y ajoute |
|---|---|
| **1 · Objectifs** | La part d'autonomie acceptée : ce que l'agent peut faire seul, ce qui exige un humain |
| **2 · Contraintes** | Règlement européen sur l'IA, résidence des données, fournisseurs de modèles autorisés |
| **3 · Contexte** | Le fournisseur de modèle comme système externe ; les MCP servers et les agents partenaires (A2A) |
| **6 · Exécution** | La boucle d'agent, les approvals humaines, les reprises après échec |
| **8 · Concepts** | Gestion du contexte et de la mémoire, guardrails (entrées et sorties), autorisation des outils, protection contre la prompt injection, évaluations, observabilité des traces |
| **10 · Qualité** | Des scénarios mesurables sur l'exactitude, le taux d'hallucination, le coût par tâche |
| **11 · Risques** | Prompt injection, dérive du modèle, coût incontrôlé, dépendance à un fournisseur |

arc42 laisse libre le contenu de chaque section. Pour un système qui appelle un modèle de langage, trois ajouts se justifient en plus : **les invariants et leur garant**, **une fiche par graphe avec le mode d'échec de chaque appel au modèle**, et **le statut de chaque affirmation**. La section suivante les montre sur un cas concret.

## Application à l'assistant de pré-consultation

L'[assistant de pré-consultation](../cas-usage-pre-consultation/index.md) recueille, avant un rendez-vous de médecine générale, ce que le médecin veut savoir, puis produit une synthèse que le médecin relit. Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Un plan inspiré d'arc42, pas recopié

Un dossier destiné à un comité gagne à commencer par une synthèse : le problème, la solution, trois décisions clés, trois risques, ce qui est demandé au comité. arc42 n'a pas de section « synthèse » ; on la place en tête et on garde une table de correspondance.

| Section du dossier | Contenu pour l'assistant | Section arc42 |
| --- | --- | --- |
| Synthèse | parcours en cinq étapes, le code possède le parcours, triage à chaque tour | 4, en résumé exécutif |
| Contexte et enjeux | gagner du temps de consultation ; RGPD, données de santé, hébergement certifié, pas de dispositif médical | 1 et 2 |
| Exigences | cas d'usage, [exigences non fonctionnelles](../cas-usage-pre-consultation/exigences.md) | 1 et 10 |
| Domaine | contextes Parcours, Triage, Synthèse ; glossaire ; invariants | 12, plus un ajout DDD |
| Vue contexte | patient, médecin, cabinet, Agenda et Identité patient existants, fournisseur de modèle | 3 |
| Vue containers | front, API, runtime d'agents, relais d'outbox, base de données, model gateway | 5 (niveau 1) |
| Architecture agentique | graphe d'un tour, état, ports, prompts, structured outputs | 5 (niveaux 2 et 3) et 8 |
| Vues dynamiques | tour nominal, tour avec red flag, fin de parcours et réactions | 6 |
| Données | stockage, chiffrement, rétention, purge après expiration | 8 |
| Sécurité | contenu patient non fiable, guardrails, échec fermé | 8 |
| Qualité et evals | evals par personas simulés, seuils bloquants en CI | 10 |
| Exploitation | déploiement, versions de prompts, alertes, coûts | 7 |
| Décisions | registre `ADR-PC-01`, `ADR-PC-02`… | 9 |
| Risques | probabilité, impact, mitigation | 11 |

La vue détaillée de ces sections est dans l'[architecture du cas d'usage](../cas-usage-pre-consultation/architecture.md). Ici, on regarde ce que la structure arc42 apporte.

### Trois ajouts propres à un système agentique

**Les invariants et leur garant.** Le domaine liste ses règles toujours vraies, et chaque ligne dit *qui* la garantit. C'est le pont entre le domaine et l'architecture :

| Invariant | Garant |
| --- | --- |
| Une étape n'est validée que si ses slots obligatoires ont une preuve valide | l'agrégat `PreConsultation`, qui vérifie les preuves avant de valider |
| Aucune progression tant que la pré-consultation est `suspendue_red_flag` | l'agrégat, qui refuse la commande, et le graphe, qui route vers `escalate` |
| Une pré-consultation terminée est immuable | l'agrégat |
| Un changement d'état et son événement sont enregistrés ensemble, ou pas du tout | l'[outbox](./outbox-idempotence.md), dans la même transaction |
| Le message d'urgence n'est jamais généré | un texte fixe, affiché par le nœud `escalate` |

Un invariant sans garant est un vœu. La colonne « garant » oblige à dire si la règle tient par la structure (l'agrégat refuse), par le routage (le graphe ne passe jamais par là) ou par un modèle (le prompt le demande). La troisième réponse doit déclencher une alerte : un prompt ne garantit rien, il oriente. Voir [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md).

**Une fiche par graphe.** La vue en briques au niveau 3 est libre. Le dossier impose un gabarit par graphe : rôle, déclencheur, état, nœuds avec leur modèle, timeout et retry, routage, modes d'échec, métriques. La ligne « mode d'échec » est obligatoire pour chaque nœud qui appelle un modèle. Pour le graphe d'un tour :

| Nœud | Appel au modèle | Mode d'échec |
| --- | --- | --- |
| `input_guard` | petit classifier, temperature 0 | échec fermé : on n'avance pas, on oriente vers un humain |
| `extract_slots` | structured output, JSON Schema strict | aucun slot proposé ; l'étape ne progresse pas, on relance |
| `write_reply` | rédaction de la réponse | réponse de repli fixe |
| `reply_guard` | classifier | échec fermé : la réponse est remplacée par la réponse de repli |

**Le statut de chaque affirmation.** Un dossier affirme beaucoup de choses. Chacune est classée : *vérifiée* (un test automatisé la prouve), *observée* (vue sur un modèle local de 7B, indicative) ou *à mesurer* (demande les modèles et les volumes cibles). C'est la réponse à la question « comment sait-on que c'est vrai ? », qu'arc42 ne pose pas explicitement.

### La chaîne de traçabilité

La structure permet de suivre un fil de bout en bout. Exemple avec l'escalade d'un red flag :

| Étape | Où dans le dossier |
| --- | --- |
| Exigence | « tout red flag détecté interrompt le parcours avant toute réponse générée » (exigences) |
| Invariant | aucune progression tant que `suspendue_red_flag` (domaine) |
| Décision | triage en couche à chaque tour, échec fermé (décisions) |
| Conception | graphe du tour : `input_guard` → `escalate` (architecture agentique) |
| Scénario | « tour avec red flag » (vues dynamiques) |
| Risque | faux négatif du input guard sur une formulation inhabituelle (risques) |
| Preuve | test d'acceptance du red flag (*vérifiée*) ; persona « red flag scripté » dans les evals (*observée*) |

Si l'un des maillons manque, la chaîne le montre. Un risque sans mitigation, une exigence sans preuve ou une décision qui ne protège aucun invariant sont des trous visibles.

## Compromis et alternatives

| Choix | Ce qu'il apporte | Ce qu'il coûte |
| --- | --- | --- |
| Plan inspiré d'arc42, renuméroté | ordre de lecture adapté au comité : synthèse, enjeux, puis technique | une table de correspondance à tenir |
| Section dédiée à l'architecture agentique | les graphes sont le cœur du sujet | elle mélange vue en briques et concepts transverses |
| Exploitation en tableau court | suffisant pour une cible non déployée | pas de vraie vue de déploiement (zones, réseaux) |
| Un fichier unique, versionné avec le code | diff, revue de code, slides générées | navigation par ancres dans un long document |
| Un fichier par section, ADR séparés | revues ciblées, moins de conflits | une vue d'ensemble à reconstituer à la publication |

Alternatives possibles :

- **Gabarit d'entreprise** (« dossier d'architecture technique ») : familier au comité, souvent centré sur l'infrastructure et pauvre sur les décisions.
- **C4 seul** : excellent pour les schémas, muet sur les exigences, les risques et les décisions.
- **Wiki** : facile à éditer, mais sans version liée au code ni revue.
- **ISO/IEC/IEEE 42010** : norme de description d'architecture (points de vue, parties prenantes). Plus rigoureuse, plus lourde ; arc42 en est une mise en pratique légère.

## Pièges

- **Remplir pour remplir.** arc42 n'exige pas les douze sections. Une section vide qui explique pourquoi elle l'est informe plus qu'une page de généralités.
- **Confondre stratégie et décisions.** La section 4 tient en une demi-page d'idées fondatrices ; le détail argumenté va dans les ADR de la section 9.
- **Le dossier qui dérive du code.** Le dossier décrit une cible ; le code n'en réalise souvent qu'une tranche. Il faut dire lequel fait foi quand ils divergent, et marquer les écarts connus.
- **Des objectifs de qualité non mesurables.** « Rapide » ou « sûr » ne se testent pas. Chaque objectif doit devenir un scénario stimulus, contexte, réponse mesurable.
- **Des valeurs non validées présentées comme acquises.** Un seuil de latence ou un taux de détection proposé doit porter la mention *(à valider)*. Elle distingue une hypothèse d'une exigence.
- **Les parties prenantes oubliées.** arc42 demande en section 1 une table des parties prenantes et de leurs attentes. Pour l'assistant : patients, médecins, secrétariat, délégué à la protection des données, exploitation. Les citer en passant ne suffit pas.
- **La vue de déploiement absente.** Pour des données de santé, la question « où tourne quoi, dans quelle zone, chez quel hébergeur » arrive vite. Mieux vaut l'ouvrir tôt, même en une page.
- **Des schémas qui ne sont plus à jour.** Un tableau modifié sans réexporter le schéma crée une incohérence silencieuse. La [fiche C4](./c4.md) en donne un exemple.

## À retenir

- arc42 = **douze sections**, du général au détaillé : objectifs, contraintes, contexte, stratégie, briques, exécution, déploiement, concepts, décisions, qualité, risques, glossaire.
- C'est un **plan**, pas une méthode de conception, et pas un formulaire à remplir intégralement.
- Les sections les plus rentables : **contexte (3), stratégie (4), décisions (9), qualité (10)**.
- Les exigences de qualité deviennent utiles quand elles sont écrites en **scénarios mesurables**.
- arc42 donne le plan, C4 fournit les schémas, les ADR portent les décisions, TOGAF fournit les contraintes d'entreprise.
- Pour un système agentique : chaque invariant a un garant, chaque appel au modèle a un mode d'échec, chaque affirmation a un statut.

## Questions d'entretien pour s'entraîner

1. Comment documentez-vous une architecture ? Quel plan utilisez-vous et pourquoi ?
2. Quelle différence entre la stratégie de solution (section 4) et les décisions d'architecture (section 9) ?
3. Donnez un exemple de scénario de qualité mesurable pour un assistant IA.
4. Comment évitez-vous que la documentation d'architecture devienne obsolète ?
5. Où placeriez-vous la description des guardrails d'un agent dans un dossier arc42 ?
6. Un invariant n'est garanti que par un prompt. Que faites-vous ?

## Exercice (1 h)

Créer le squelette du dossier arc42 d'un projet de migration d'un bus d'intégration TIBCO vers des services Spring Boot et Kafka, outillé par des agents. Point de départ : le dossier vit dans le dépôt du projet, les diagrammes C4 sont décrits en texte, et 8 à 12 ADR sont indexés en section 9.

1. section 1 : trois à cinq objectifs de qualité classés ;
2. section 3 : le contexte (diagramme C4, voir [Modèle C4](c4.md)) et le tableau des interfaces ;
3. section 10 : quatre scénarios de qualité mesurables ;
4. section 11 : les trois principaux risques.

Les autres sections restent marquées « à compléter ».

## Voir aussi

- [Modèle C4](./c4.md)
- [ADR](./adr.md)
- [TOGAF](togaf.md)
- [DDD stratégique](./ddd-strategique.md)
- [Cas d'usage : exigences](../cas-usage-pre-consultation/exigences.md)
- [Cas d'usage : architecture](../cas-usage-pre-consultation/architecture.md)
- [Evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md)

## Sources

- [arc42 — site officiel, vue d'ensemble des 12 sections](https://arc42.org/overview)
- [arc42 — téléchargements et versions](https://arc42.org/download)
- [arc42 — documentation, conseils et exemples par section](https://docs.arc42.org/home/)
- [arc42 — exemples de dossiers](https://examples.arc42.org/sections/)
- [Brief introduction to arc42 — INNOQ, Gernot Starke](https://www.innoq.com/en/blog/brief-introduction-to-arc42/)
- [Communicating Software Architectures with arc42 — Starke et Hruschka, Leanpub](https://leanpub.com/arc42inpractice)
- Gernot Starke, Michael Simons, Stefan Zörner, Ralf D. Müller, *arc42 by Example* (Leanpub).
- Norme ISO/IEC/IEEE 42010, *Architecture description*.
- Simon Brown, [c4model.com](https://c4model.com), pour les schémas des sections 3, 5 et 6.
