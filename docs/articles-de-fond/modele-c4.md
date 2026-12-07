---
title: "Le modèle C4 en profondeur"
sidebar_label: Modèle C4
sidebar_position: 2
description: "Le modèle C4 en profondeur : quatre abstractions, quatre niveaux, diagrammes complémentaires, notation, outils et erreurs fréquentes, appliqué au voyage."
---

# Le modèle C4 : dessiner une architecture comme une carte qu'on zoome

*7 décembre 2026 · article de fond, outil du portfolio EIMP (architecture C4) de la [carte](../parcours/carte-des-sujets.md)*

Le modèle C4 est une méthode pour dessiner l'architecture d'un logiciel à **quatre niveaux de zoom** : contexte, conteneurs, composants, code. Il a été créé par Simon Brown entre 2006 et 2011, à partir d'un constat simple : les schémas d'architecture sont soit trop vagues pour servir, soit trop détaillés pour être tenus à jour.

L'image qu'il utilise est celle d'une carte en ligne : on part du pays, on zoome sur la ville, puis sur le quartier, puis sur la rue. Chaque niveau raconte une histoire différente à un public différent.

:::tip En une phrase
C4 n'est pas une notation : c'est un **vocabulaire** (personne, système, conteneur, composant) et une **hiérarchie de zooms**. Les boîtes et les flèches, on les dessine comme on veut, à condition qu'elles soient lisibles sans explication orale.
:::

---

## 1. Le problème que C4 résout

Tout le monde a vu ce schéma : une vingtaine de boîtes de couleurs différentes, des flèches sans légende, le mot « Backend » au milieu, et une base de données qui ressemble à un cylindre. Il a été dessiné pour une réunion, personne ne sait plus ce que signifie le rouge, et il ne correspond plus au code.

Les causes sont toujours les mêmes :

| Symptôme | Cause |
|---|---|
| On mélange un serveur, un microservice et une classe sur le même schéma | Pas de niveaux d'abstraction partagés |
| Les flèches ne disent pas ce qui circule | Pas de règle sur les relations |
| Les couleurs et les formes changent d'un schéma à l'autre | Pas de légende |
| Le schéma ne sert qu'à l'auteur | Il a été pensé pour une seule audience |

UML répondait à une partie du problème, mais il est perçu comme lourd et peu d'équipes l'utilisent encore. C4 prend le parti inverse : très peu de concepts, aucune notation imposée.

## 2. Les quatre abstractions

Tout le modèle repose sur quatre types d'éléments, emboîtés.

```mermaid
flowchart TB
    P["Personne<br/>un humain qui utilise le système"]
    S["Système logiciel<br/>ce qui apporte de la valeur à ses utilisateurs"]
    C["Conteneur<br/>une application ou un stockage qui s'exécute à part"]
    K["Composant<br/>un regroupement de code derrière une interface"]
    S -->|est fait de| C -->|est fait de| K
    P -.->|utilise| S
```

| Abstraction | Définition | Exemples |
|---|---|---|
| **Personne** | Un utilisateur humain, ou un rôle | Voyageur, agent du centre de contact, administrateur |
| **Système logiciel** | Le plus haut niveau : quelque chose qu'une équipe possède et qui rend un service | La plateforme de réservation, le GDS d'un partenaire, la passerelle de paiement |
| **Conteneur** | Une unité qui **s'exécute séparément** ou **stocke des données** | Une application Spring Boot, une SPA, une base PostgreSQL, un topic Kafka, une fonction serverless |
| **Composant** | Un regroupement de code dans un conteneur, avec une responsabilité claire | Le contrôleur de réservation, le service de tarification, l'adaptateur NDC |

Attention au piège : **conteneur n'a rien à voir avec Docker**. Simon Brown a choisi le mot avant que Docker ne soit populaire. Un conteneur C4 est une unité d'exécution ou de stockage, qu'elle tourne dans Docker, sur une VM ou dans un navigateur.

## 3. Les quatre niveaux de diagrammes

### Niveau 1 · Contexte du système

**Question :** que fait le système, pour qui, et avec quoi interagit-il ?
**Audience :** tout le monde, y compris le métier et la direction.
**Contenu :** le système au centre, ses utilisateurs, les systèmes externes. Aucune technologie.

```mermaid
flowchart TB
    V(["Voyageur"])
    A["Assistant IA externe<br/><i>Système externe</i>"]
    P["<b>Plateforme de voyage</b><br/>Recherche, tarifie et réserve des voyages"]
    G["GDS et compagnies<br/><i>Système externe</i><br/>Inventaire et tarifs"]
    PAY["Prestataire de paiement<br/><i>Système externe</i>"]
    IAM["Fournisseur d'identité<br/><i>Système externe</i>"]
    V -->|"discute avec"| A
    V -->|"réserve en direct sur"| P
    A -->|"recherche et réserve via MCP"| P
    P -->|"interroge les offres NDC/EDIFACT"| G
    P -->|"encaisse via"| PAY
    A -->|"obtient un jeton délégué de"| IAM
    style P fill:#1d4f91,color:#fff
```

C'est le schéma le plus utile et le plus négligé. Il change rarement, il tient sur une slide, et il règle en dix minutes la question du périmètre.

### Niveau 2 · Conteneurs

**Question :** quelles sont les grandes briques techniques, et comment communiquent-elles ?
**Audience :** architectes, développeurs, exploitation.
**Contenu :** les applications et les stockages du système, avec leur technologie et leurs protocoles.

```mermaid
flowchart TB
    A["Assistant IA externe"]
    V(["Voyageur"])
    subgraph PL["Plateforme de voyage"]
        WEB["Application web<br/><i>React</i>"]
        GW["Passerelle API<br/><i>Kong</i><br/>authentification, quotas"]
        MCP["Serveur MCP<br/><i>Spring AI</i><br/>expose les outils aux agents"]
        BK["Service de réservation<br/><i>Spring Boot</i>"]
        PR["Service de tarification<br/><i>Spring Boot</i>"]
        K[("Bus d'événements<br/><i>Kafka</i>")]
        DB[("Base des PNR<br/><i>PostgreSQL</i>")]
        C[("Cache des offres<br/><i>Redis</i>")]
    end
    G["GDS et compagnies"]
    V -->|HTTPS| WEB --> GW
    A -->|"MCP / HTTPS + OAuth2"| GW --> MCP
    MCP -->|REST| PR
    MCP -->|REST| BK
    PR --> C
    PR -->|NDC| G
    BK --> DB
    BK -->|"publie ReservationConfirmee"| K
```

C'est le niveau où se prennent la plupart des décisions d'architecture solution : découpage, protocoles, persistance, frontières de sécurité. Pour un dossier d'architecture, les niveaux 1 et 2 suffisent souvent.

### Niveau 3 · Composants

**Question :** comment un conteneur est-il organisé à l'intérieur ?
**Audience :** les développeurs de ce conteneur.
**Contenu :** les composants d'**un seul** conteneur, leurs responsabilités, leurs dépendances.

```mermaid
flowchart TB
    GW["Passerelle API"]
    subgraph MCP["Serveur MCP · Spring AI"]
        T1["Outil rechercherOffres"]
        T2["Outil verifierPrix"]
        T3["Outil reserver<br/>exige une confirmation"]
        AZ["Contrôle d'autorisation<br/>portée du jeton délégué"]
        AU["Journal d'audit"]
        CL["Clients REST<br/>tarification, réservation"]
    end
    GW --> AZ
    AZ --> T1 & T2 & T3
    T1 & T2 & T3 --> CL
    T1 & T2 & T3 --> AU
```

On ne fait ce niveau que pour les conteneurs complexes ou critiques. Ici, il montre un point d'architecture important : l'autorisation et l'audit sont des composants transverses, pas une affaire de chaque outil.

### Niveau 4 · Code

**Question :** comment un composant est-il implémenté ?
**Contenu :** diagramme de classes UML, modèle entité-relation.

Simon Brown lui-même recommande de **ne pas le dessiner à la main** : l'IDE le génère à la demande, et un schéma de code maintenu manuellement est faux au bout de deux semaines.

## 4. Les diagrammes complémentaires

Les quatre niveaux décrivent une structure statique. Trois diagrammes complètent le modèle.

| Diagramme | À quoi il sert | Quand l'utiliser |
|---|---|---|
| **Paysage des systèmes** (*system landscape*) | Montrer tous les systèmes d'une organisation et leurs liens. C'est un niveau 1 élargi | Cartographie d'un SI, travail d'architecture d'entreprise |
| **Dynamique** (*dynamic*) | Montrer l'ordre des échanges pour un scénario précis | Un parcours critique, une séquence d'autorisation |
| **Déploiement** (*deployment*) | Placer les conteneurs sur l'infrastructure : clusters, régions, nœuds | Dossier d'exploitation, haute disponibilité, sécurité réseau |

Le diagramme dynamique, pour la réservation par un agent :

```mermaid
sequenceDiagram
    participant A as Assistant IA
    participant GW as Passerelle API
    participant M as Serveur MCP
    participant P as Tarification
    participant B as Réservation
    A->>GW: 1. appel reserver(offreId), jeton délégué
    GW->>M: 2. jeton validé, quotas OK
    M->>P: 3. le prix est-il toujours valable ?
    P-->>M: 4. oui, valable 15 min
    M-->>A: 5. confirmation requise : récapitulatif
    A->>M: 6. le voyageur a confirmé
    M->>B: 7. créer la réservation
    B-->>M: 8. PNR créé
    M-->>A: 9. référence de réservation
```

Le paysage des systèmes fait le pont avec [TOGAF](togaf.md) : c'est l'équivalent C4 d'une cartographie applicative d'architecture d'entreprise.

## 5. Les règles de notation

C4 n'impose pas de formes ni de couleurs, mais impose une discipline. La liste de vérification tient en quelques points :

- **chaque diagramme a un titre** qui dit son type et son périmètre (« Conteneurs · Plateforme de voyage ») ;
- **chaque élément indique son type** (personne, système, conteneur, composant), son nom, sa **technologie** à partir du niveau 2, et une phrase de **responsabilité** ;
- **chaque flèche est unidirectionnelle et étiquetée** : ce qui circule ou l'intention (« publie ReservationConfirmee »), et le protocole au niveau 2 (« REST/HTTPS », « Kafka ») ;
- **une légende** explique les formes, les couleurs et les styles de traits ;
- **les acronymes sont expliqués** ou évités ;
- le schéma doit se comprendre **sans que l'auteur soit dans la pièce**.

Une flèche étiquetée « utilise » ne dit rien. « Envoie la demande de paiement (JSON/HTTPS) » dit tout.

## 6. Les outils

On peut faire du C4 sur un tableau blanc. Mais pour un dossier vivant, l'approche **diagrammes comme code** l'emporte : les schémas sont versionnés avec le code et relus en revue.

| Outil | Approche | Points forts | Limites |
|---|---|---|---|
| **Structurizr** (DSL) | Un **modèle** unique, plusieurs **vues** générées | Cohérence garantie entre les niveaux, outil de l'auteur de C4 | Un langage de plus à apprendre |
| **PlantUML + C4-PlantUML** | Une bibliothèque de macros par diagramme | Très répandu, s'intègre partout | Chaque diagramme est indépendant : rien n'empêche les incohérences |
| **Mermaid** (`C4Context`, ou des `flowchart`) | Texte rendu par la plateforme | Affiché nativement dans GitHub, GitLab, Docusaurus | Support C4 encore limité |
| **draw.io / diagrams.net** | Dessin à la souris, bibliothèque C4 | Rapide, accessible aux non-développeurs | Pas de modèle, dérive facile |

La différence entre **modèle** et **dessin** est importante. Dans Structurizr, je déclare une fois que le service de réservation publie dans Kafka ; cette relation apparaît automatiquement dans toutes les vues concernées. Dans un outil de dessin, je dois la redessiner sur chaque schéma, et j'oublierai.

Un extrait de DSL Structurizr pour le cas voyage :

```text
workspace "Plateforme de voyage" {
    model {
        voyageur = person "Voyageur"
        assistant = softwareSystem "Assistant IA externe"
        plateforme = softwareSystem "Plateforme de voyage" {
            mcp = container "Serveur MCP" "Expose les outils aux agents" "Spring AI"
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

## 7. Les erreurs fréquentes

| Erreur | Pourquoi c'est un problème | Correction |
|---|---|---|
| Mélanger les niveaux | Un composant à côté d'un système externe : on ne sait plus quel zoom on regarde | Un diagramme = un niveau = un périmètre |
| Confondre conteneur et Docker | On dessine des pods au lieu des applications | Le déploiement a son propre diagramme |
| Dessiner un composant par classe | Le niveau 3 devient illisible et obsolète | Regrouper par responsabilité ; générer le niveau 4 |
| Représenter Kafka comme un seul conteneur partagé par tout le SI | On perd qui produit et qui consomme quoi | Montrer les topics importants, ou étiqueter les flèches avec les événements |
| Oublier le niveau 1 | Le périmètre reste flou, on découvre les dépendances externes en production | Toujours commencer par le contexte |
| Flèches bidirectionnelles | On ne sait plus qui initie l'échange | Une flèche par sens, chacune étiquetée |

Le cas de Kafka mérite un mot, parce qu'il me concerne directement. Dans un système orienté événements, le bus est un conteneur d'infrastructure ; ce qui intéresse le lecteur, c'est le **contrat** : qui publie quel événement, qui le consomme. Une bonne pratique consiste à étiqueter les flèches avec le nom de l'événement et à documenter les contrats à part, en AsyncAPI par exemple.

## 8. Et pour l'IA agentique ?

C4 n'a pas d'abstraction « agent », et c'est une bonne chose : un agent se modélise très bien avec ce qui existe.

- **L'agent est un conteneur** (une application qui s'exécute) ou un **composant** s'il vit dans une application plus large. Sa technologie l'indique : « Spring AI, Claude ».
- **Le modèle de langage est un système externe** quand il est appelé par API chez un fournisseur. C'est une dépendance externe avec ses risques : disponibilité, coût, données qui sortent.
- **Un serveur MCP est un conteneur**, et chaque outil exposé peut devenir un composant au niveau 3.
- **Les flèches portent les frontières de confiance.** Étiqueter « MCP/HTTPS + jeton délégué » rend visible la question de sécurité au bon niveau.
- **Le diagramme dynamique** est idéal pour la boucle d'agent ou une séquence avec validation humaine.

Pour EIMP, l'objectif du portfolio est un jeu de trois diagrammes : contexte (EIMP, les architectes, le dépôt TIBCO, le fournisseur de LLM, GitLab), conteneurs (les agents, le serveur MCP, la base des analyses, l'interface d'approbation), et un dynamique pour l'analyse d'un flux TIBCO de bout en bout.

---

## À retenir

- C4 = quatre abstractions (**personne, système, conteneur, composant**) et quatre niveaux de zoom (**contexte, conteneurs, composants, code**).
- Un **conteneur** est une unité qui s'exécute ou stocke des données, pas un conteneur Docker.
- Les niveaux **1 et 2** rendent l'essentiel des services ; le niveau 4 se génère.
- Trois diagrammes complémentaires : **paysage, dynamique, déploiement**.
- Une flèche sans étiquette est une flèche inutile ; un schéma sans légende est un schéma pour son auteur.
- Préférer un **modèle** (Structurizr) à des dessins indépendants quand le dossier doit vivre.

## Questions d'entretien pour s'entraîner

1. Expliquez la différence entre un système logiciel et un conteneur dans C4.
2. Quels diagrammes montreriez-vous à un comité de direction ? À une équipe de développement ? À l'exploitation ?
3. Comment représenteriez-vous un agent IA et le modèle de langage qu'il appelle ?
4. Pourquoi ne pas dessiner le niveau 4 à la main ?
5. Comment éviter que les diagrammes divergent du code ?

## Exercice (1 h)

1. Dessiner le diagramme de **contexte** d'EIMP en Structurizr DSL (ou en Mermaid dans ce dépôt).
2. Dessiner le diagramme de **conteneurs** : agents, serveur MCP, stockage, interface d'approbation humaine.
3. Relire la liste de vérification de la section 5 et corriger chaque écart.

Ces diagrammes iront dans les sections 3 et 5 du dossier [arc42](arc42.md).

## Voir aussi

- La fiche [Modèle C4](../conception/c4.md), appliquée au cas pré-consultation.

## Sources

- [The C4 model for visualising software architecture — site officiel](https://c4model.com/)
- [C4 model — Wikipédia](https://en.wikipedia.org/wiki/C4_model)
- [Structurizr](https://structurizr.com/)
- [The C4 model for software architecture — InfoQ, Simon Brown](https://www.infoq.com/articles/C4-architecture-model/)
- [C4 model, FAQ](https://c4model.com/faq)
