---
title: "Le modèle C4 en profondeur"
sidebar_label: Modèle C4
sidebar_position: 2
description: "Le modèle C4 en profondeur : quatre abstractions, quatre niveaux, diagrammes complémentaires, notation, outils et erreurs fréquentes, appliqué au voyage."
---

# Le modèle C4 : dessiner une architecture comme une carte qu'on zoome

*Article de fond, en complément de la [carte des sujets](../parcours/carte-des-sujets.md).*

Le modèle C4 est une méthode pour dessiner l'architecture d'un logiciel à **quatre niveaux de zoom** : contexte, containers, components, code. Il a été créé par Simon Brown entre 2006 et 2011, à partir d'un constat simple : les schémas d'architecture sont soit trop vagues pour servir, soit trop détaillés pour être tenus à jour.

L'image qu'il utilise est celle d'une carte en ligne : on part du pays, on zoome sur la ville, puis sur le quartier, puis sur la rue. Chaque niveau raconte une histoire différente à un public différent.

:::tip En une phrase
C4 n'est pas une notation : c'est un **vocabulaire** (personne, système, container, component) et une **hiérarchie de zooms**. Les boîtes et les flèches, on les dessine comme on veut, à condition qu'elles soient lisibles sans explication orale.
:::

---

## Le problème que C4 résout

Tout le monde a vu ce schéma : une vingtaine de boîtes de couleurs différentes, des flèches sans légende, le mot « Backend » au milieu, et une base de données qui ressemble à un cylindre. Il a été dessiné pour une réunion, personne ne sait plus ce que signifie le rouge, et il ne correspond plus au code.

Les causes sont toujours les mêmes :

| Symptôme | Cause |
|---|---|
| On mélange un serveur, un microservice et une classe sur le même schéma | Pas de niveaux d'abstraction partagés |
| Les flèches ne disent pas ce qui circule | Pas de règle sur les relations |
| Les couleurs et les formes changent d'un schéma à l'autre | Pas de légende |
| Le schéma ne sert qu'à l'auteur | Il a été pensé pour une seule audience |

UML répondait à une partie du problème, mais il est perçu comme lourd et peu d'équipes l'utilisent encore. C4 prend le parti inverse : très peu de concepts, aucune notation imposée.

## Les quatre abstractions

Tout le modèle repose sur quatre types d'éléments, emboîtés.

[![Les quatre abstractions C4 : une personne utilise un système logiciel, fait de containers, eux-mêmes faits de components](/img/schemas/fond-c4-abstractions.drawio.svg)](pathname:///img/schemas/fond-c4-abstractions.drawio.svg)

*Personne, système logiciel, container, component : quatre abstractions emboîtées.*

| Abstraction | Définition | Exemples |
|---|---|---|
| **Personne** | Un utilisateur humain, ou un rôle | Voyageur, agent du centre de contact, administrateur |
| **Système logiciel** | Le plus haut niveau : quelque chose qu'une équipe possède et qui rend un service | La plateforme de réservation, le GDS d'un partenaire, la passerelle de paiement |
| **Container** | Une unité qui **s'exécute séparément** ou **stocke des données** | Une application Spring Boot, une SPA, une base PostgreSQL, un topic Kafka, une fonction serverless |
| **Component** | Un regroupement de code dans un container, avec une responsabilité claire | Le contrôleur de réservation, le service de tarification, l'adaptateur NDC |

Attention au piège : **container n'a rien à voir avec Docker**. Simon Brown a choisi le mot avant que Docker ne soit populaire. Un container C4 est une unité d'exécution ou de stockage, qu'elle tourne dans Docker, sur une VM ou dans un navigateur.

## Les quatre niveaux de diagrammes

### Niveau 1 · Contexte du système

**Question :** que fait le système, pour qui, et avec quoi interagit-il ?
**Audience :** tout le monde, y compris le métier et la direction.
**Contenu :** le système au centre, ses utilisateurs, les systèmes externes. Aucune technologie.

[![Diagramme de contexte : le voyageur, l'assistant IA externe, l'identity provider, les GDS et compagnies et le prestataire de paiement autour de la plateforme de voyage](/img/schemas/fond-c4-contexte.drawio.svg)](pathname:///img/schemas/fond-c4-contexte.drawio.svg)

*Niveau 1 : la plateforme au centre, ses utilisateurs et ses systèmes externes, sans technologie.*

C'est le schéma le plus utile et le plus négligé. Il change rarement, il tient sur une slide, et il règle en dix minutes la question du périmètre.

### Niveau 2 · Containers

**Question :** quelles sont les grandes briques techniques, et comment communiquent-elles ?
**Audience :** architectes, développeurs, exploitation.
**Contenu :** les applications et les stockages du système, avec leur technologie et leurs protocoles.

[![Diagramme de containers de la plateforme de voyage : application web, API gateway, MCP server, services de tarification et de réservation, cache Redis, base PostgreSQL, bus Kafka](/img/schemas/fond-c4-containers.drawio.svg)](pathname:///img/schemas/fond-c4-containers.drawio.svg)

*Niveau 2 : les containers, leur technologie et leurs protocoles.*

C'est le niveau où se prennent la plupart des décisions d'architecture solution : découpage, protocoles, persistance, frontières de sécurité. Pour un dossier d'architecture, les niveaux 1 et 2 suffisent souvent.

### Niveau 3 · Components

**Question :** comment un container est-il organisé à l'intérieur ?
**Audience :** les développeurs de ce container.
**Contenu :** les components d'**un seul** container, leurs responsabilités, leurs dépendances.

[![Diagramme de components du MCP server : contrôle d'autorisation, trois tools, clients REST et journal d'audit](/img/schemas/fond-c4-components.drawio.svg)](pathname:///img/schemas/fond-c4-components.drawio.svg)

*Niveau 3 : l'intérieur du MCP server ; l'autorisation et l'audit sont transverses.*

On ne fait ce niveau que pour les containers complexes ou critiques. Ici, il montre un point d'architecture important : l'autorisation et l'audit sont des components transverses, pas une affaire de chaque tool.

### Niveau 4 · Code

**Question :** comment un component est-il implémenté ?
**Contenu :** diagramme de classes UML, modèle entité-relation.

Simon Brown lui-même recommande de **ne pas le dessiner à la main** : l'IDE le génère à la demande, et un schéma de code maintenu manuellement est faux au bout de deux semaines.

## Les diagrammes complémentaires

Les quatre niveaux décrivent une structure statique. Trois diagrammes complètent le modèle.

| Diagramme | À quoi il sert | Quand l'utiliser |
|---|---|---|
| **Paysage des systèmes** (*system landscape*) | Montrer tous les systèmes d'une organisation et leurs liens. C'est un niveau 1 élargi | Cartographie d'un SI, travail d'architecture d'entreprise |
| **Dynamique** (*dynamic*) | Montrer l'ordre des échanges pour un scénario précis | Un parcours critique, une séquence d'autorisation |
| **Déploiement** (*deployment*) | Placer les containers sur l'infrastructure : clusters, régions, nœuds | Dossier d'exploitation, haute disponibilité, sécurité réseau |

Le diagramme dynamique, pour la réservation par un agent :

[![Diagramme dynamique en neuf étapes : tool call reserver, validation du token, revalidation du prix, confirmation du voyageur, création du PNR](/img/schemas/fond-c4-dynamique.drawio.svg)](pathname:///img/schemas/fond-c4-dynamique.drawio.svg)

*Le diagramme dynamique de la réservation par un agent, avec confirmation du voyageur.*

Le paysage des systèmes fait le pont avec [TOGAF](togaf.md) : c'est l'équivalent C4 d'une cartographie applicative d'architecture d'entreprise.

## Les règles de notation

C4 n'impose pas de formes ni de couleurs, mais impose une discipline. La liste de vérification tient en quelques points :

- **chaque diagramme a un titre** qui dit son type et son périmètre (« Containers · Plateforme de voyage ») ;
- **chaque élément indique son type** (personne, système, container, component), son nom, sa **technologie** à partir du niveau 2, et une phrase de **responsabilité** ;
- **chaque flèche est unidirectionnelle et étiquetée** : ce qui circule ou l'intention (« publie ReservationConfirmee »), et le protocole au niveau 2 (« REST/HTTPS », « Kafka ») ;
- **une légende** explique les formes, les couleurs et les styles de traits ;
- **les acronymes sont expliqués** ou évités ;
- le schéma doit se comprendre **sans que l'auteur soit dans la pièce**.

Une flèche étiquetée « utilise » ne dit rien. « Envoie la demande de paiement (JSON/HTTPS) » dit tout.

## Les outils

On peut faire du C4 sur un tableau blanc. Mais pour un dossier vivant, l'approche **diagrammes comme code** l'emporte : les schémas sont versionnés avec le code et relus en revue.

| Outil | Approche | Points forts | Limites |
|---|---|---|---|
| **Structurizr** (DSL) | Un **modèle** unique, plusieurs **vues** générées | Cohérence garantie entre les niveaux, outil de l'auteur de C4 | Un langage de plus à apprendre |
| **PlantUML + C4-PlantUML** | Une bibliothèque de macros par diagramme | Très répandu, s'intègre partout | Chaque diagramme est indépendant : rien n'empêche les incohérences |
| **Mermaid** (`C4Context`, ou des `flowchart`) | Texte rendu par la plateforme | Affiché nativement dans GitHub, GitLab, Docusaurus | Support C4 encore limité |
| **draw.io / diagrams.net** | Dessin à la souris, bibliothèque C4 | Rapide, accessible aux non-développeurs | Pas de modèle, dérive facile |

La différence entre **modèle** et **dessin** est importante. Dans Structurizr, on déclare une fois que le service de réservation publie dans Kafka ; cette relation apparaît automatiquement dans toutes les vues concernées. Dans un outil de dessin, il faut la redessiner sur chaque schéma, et l'oubli est presque certain.

Un extrait de DSL Structurizr pour le cas voyage :

```text
workspace "Plateforme de voyage" {
    model {
        voyageur = person "Voyageur"
        assistant = softwareSystem "Assistant IA externe"
        plateforme = softwareSystem "Plateforme de voyage" {
            mcp = container "MCP server" "Expose les outils aux agents" "Spring AI"
            resa = container "Service de réservation" "Crée et modifie les PNR" "Spring Boot"
            bus = container "Bus d'événements" "Diffuse les changements" "Kafka"
        }
        voyageur -> assistant "Discute avec"
        assistant -> mcp "Appelle les outils" "MCP/HTTPS"
        mcp -> resa "Demande une réservation" "REST"
        resa -> bus "Publie ReservationConfirmee"
    }
    views {
        systemContext plateforme { include * autolayout }
        container plateforme { include * autolayout }
    }
}
```

## Les erreurs fréquentes

| Erreur | Pourquoi c'est un problème | Correction |
|---|---|---|
| Mélanger les niveaux | Un component à côté d'un système externe : on ne sait plus quel zoom on regarde | Un diagramme = un niveau = un périmètre |
| Confondre container et Docker | On dessine des pods au lieu des applications | Le déploiement a son propre diagramme |
| Dessiner un component par classe | Le niveau 3 devient illisible et obsolète | Regrouper par responsabilité ; générer le niveau 4 |
| Représenter Kafka comme un seul container partagé par tout le SI | On perd qui produit et qui consomme quoi | Montrer les topics importants, ou étiqueter les flèches avec les événements |
| Oublier le niveau 1 | Le périmètre reste flou, on découvre les dépendances externes en production | Toujours commencer par le contexte |
| Flèches bidirectionnelles | On ne sait plus qui initie l'échange | Une flèche par sens, chacune étiquetée |

Le cas de Kafka mérite un mot, parce qu'il concerne directement l'architecte d'intégration. Dans un système orienté événements, le bus est un container d'infrastructure ; ce qui intéresse le lecteur, c'est le **contrat** : qui publie quel événement, qui le consomme. Une bonne pratique consiste à étiqueter les flèches avec le nom de l'événement et à documenter les contrats à part, en AsyncAPI par exemple.

## Et pour l'IA agentique ?

C4 n'a pas d'abstraction « agent », et c'est une bonne chose : un agent se modélise très bien avec ce qui existe.

- **L'agent est un container** (une application qui s'exécute) ou un **component** s'il vit dans une application plus large. Sa technologie l'indique : « Spring AI, Claude ».
- **Le modèle de langage est un système externe** quand il est appelé par API chez un fournisseur. C'est une dépendance externe avec ses risques : disponibilité, coût, données qui sortent.
- **Un MCP server est un container**, et chaque tool exposé peut devenir un component au niveau 3.
- **Les flèches portent les trust boundaries.** Étiqueter « MCP/HTTPS + token délégué » rend visible la question de sécurité au bon niveau.
- **Le diagramme dynamique** est idéal pour la boucle d'agent ou une séquence avec approval humaine.

### Application : un outil agentique de migration TIBCO vers Spring Boot et Kafka

Pour un outil à base d'agents qui accompagne la migration de flux TIBCO vers Spring Boot et Kafka, un jeu de trois diagrammes suffit : contexte (l'outil, les architectes, le dépôt TIBCO, le fournisseur de LLM, GitLab), containers (les agents, le MCP server, la base des analyses, l'interface d'approval), et un dynamique pour l'analyse d'un flux TIBCO de bout en bout.

---

## À retenir

- C4 = quatre abstractions (**personne, système, container, component**) et quatre niveaux de zoom (**contexte, containers, components, code**).
- Un **container** est une unité qui s'exécute ou stocke des données, pas un conteneur Docker.
- Les niveaux **1 et 2** rendent l'essentiel des services ; le niveau 4 se génère.
- Trois diagrammes complémentaires : **paysage, dynamique, déploiement**.
- Une flèche sans étiquette est une flèche inutile ; un schéma sans légende est un schéma pour son auteur.
- Préférer un **modèle** (Structurizr) à des dessins indépendants quand le dossier doit vivre.

## Questions d'entretien pour s'entraîner

1. Expliquez la différence entre un système logiciel et un container dans C4.
2. Quels diagrammes montreriez-vous à un comité de direction ? À une équipe de développement ? À l'exploitation ?
3. Comment représenteriez-vous un agent IA et le modèle de langage qu'il appelle ?
4. Pourquoi ne pas dessiner le niveau 4 à la main ?
5. Comment éviter que les diagrammes divergent du code ?

## Exercice (1 h)

1. Dessiner le diagramme de **contexte** d'un outil agentique de migration TIBCO vers Spring Boot et Kafka, en Structurizr DSL (ou en draw.io).
2. Dessiner le diagramme de **containers** : agents, MCP server, stockage, interface d'approval humaine.
3. Relire la liste de vérification des règles de notation et corriger chaque écart.

Ces diagrammes iront dans les sections 3 et 5 du dossier [arc42](arc42.md).

## Voir aussi

- La fiche [Modèle C4](../conception/c4.md), appliquée au cas pré-consultation.

## Sources

- [The C4 model for visualising software architecture — site officiel](https://c4model.com/)
- [C4 model — Wikipédia](https://en.wikipedia.org/wiki/C4_model)
- [Structurizr](https://structurizr.com/)
- [The C4 model for software architecture — InfoQ, Simon Brown](https://www.infoq.com/articles/C4-architecture-model/)
- [C4 model, FAQ](https://c4model.com/faq)
