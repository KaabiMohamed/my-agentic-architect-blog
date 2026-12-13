---
name: schemas-c4
description: Règle du projet pour tout schéma technique du blog d'architecture : chaque schéma qui montre des systèmes, des applications, des stockages, des personnes et leurs échanges suit le modèle C4 (contexte, containers, composants, dynamique, déploiement), construit avec outils/schemas/c4.py et contrôlé par verifier_c4.py. À utiliser dès qu'on crée, modifie, corrige ou relit un schéma draw.io, un fichier outils/schemas/*.py ou une image static/img/schemas/*.drawio.svg, y compris pour une fiche pattern, un cas d'usage, un ADR ou une explication d'architecture, même si l'utilisateur dit seulement « ajoute un schéma », « le schéma n'est pas clair » ou « dessine le flux ».
---

# Schémas techniques au modèle C4

Dans ce projet, **tout schéma technique respecte le modèle C4**. Un schéma technique montre des éléments logiciels (personnes, systèmes, applications, stockages, files) et leurs relations, leurs échanges ou leur déploiement.

Pourquoi : un lecteur qui connaît C4 doit pouvoir lire n'importe quel schéma du site sans légende orale. Il voit le niveau de zoom, sait ce qu'est chaque boîte et ce que porte chaque flèche. Des boîtes et flèches libres laissent deviner ce qui appartient à quoi. C'est exactement ce qu'on reprochait au premier schéma de listen to yourself : on ne voyait pas que le consommateur interne et la base faisaient partie du même service.

La référence de vocabulaire est l'article du site `docs/conception/c4.md` (section « Les règles de notation »). Ce skill rend ces règles applicables et vérifiables.

## 1. Classer le schéma

Chaque module `outils/schemas/<nom>.py` déclare `TYPE_SCHEMA`. Choisir avec ce tableau :

| Ce que le schéma montre | TYPE_SCHEMA |
| --- | --- |
| Qui utilise le système et avec quels systèmes il échange | `contexte` |
| Tous les systèmes d'une organisation et leurs liens | `paysage` |
| Les applications et stockages qui composent un système, avec leurs protocoles | `containers` |
| L'intérieur d'un container | `composants` |
| L'ordre des échanges pour un scénario précis (un pattern, un parcours, une panne) | `dynamique` |
| Où tournent les containers : clusters, régions, nœuds | `deploiement` |
| Le comportement d'un seul élément : états d'un événement, d'un agrégat, graphe d'un agent | `etats` (complément admis, hors C4) |
| Les étapes d'un traitement à l'intérieur d'un seul élément : pipeline RAG, couches de guardrails, pipeline d'evals | `processus` (complément admis, hors C4, comme un diagramme d'activité) |
| Un sujet non technique : rôles, cycle d'une méthode, carte de notions | `conceptuel` (hors C4) |

Repères :
- **Fiche pattern** : `dynamique` par défaut, parce qu'un pattern se comprend par l'ordre des échanges. Choisir `containers` seulement si le pattern est une structure sans scénario (sidecar, API gateway).
- **Cas d'usage** : `contexte` puis `containers` pour l'architecture, `dynamique` pour un parcours critique (saga, approval).
- **Séquence** de type UML entre containers : c'est un `dynamique`, style séquence admis. Les participants restent des éléments C4 typés, posés en haut, avec `c4.ligne_de_vie` et `c4.message` (voir plus bas).
- **Architecture hexagonale** : c'est un diagramme de `composants`. La frontière du container (`c4.frontiere(..., type_="Container")`) contient le cœur (cas d'usage, domaine) et les ports. Les adaptateurs sont des composants posés sur le bord. Les flèches disent « appelle » ou « implémente ». Garder la disposition en anneau qui fait comprendre le sens des dépendances : C4 n'impose aucune forme.
- **DFD d'un threat model** : c'est un diagramme de `containers`. Les frontières de confiance sont des `c4.groupe` (« Frontière de confiance : Internet »), et chaque flux est une relation étiquetée par ce qui circule, avec son protocole.
- En cas de doute entre `processus` et `dynamique` : si les boîtes sont des étapes d'un traitement, c'est `processus`. Si ce sont des éléments déployables qui s'échangent quelque chose, c'est `dynamique`.
- En cas de doute entre `etats` et `dynamique` : si les boîtes sont des **éléments logiciels**, c'est `dynamique`. Si ce sont des **états** d'une même chose, c'est `etats`.

`etats` et `conceptuel` ne sont pas une échappatoire. Un schéma qui montre plusieurs applications qui s'échangent quelque chose est technique, même s'il est petit.

## 2. Construire avec `c4.py`

Ne pas appeler `d.box` ni `d.edge` directement dans un schéma C4 : passer par `outils/schemas/c4.py`. Chaque fonction pose le bon type, la bonne forme et la bonne couleur, puis enregistre l'élément pour le vérificateur.

```python
import c4

TYPE_SCHEMA = "dynamique"
d = c4.diagramme("dynamique", "Listen to yourself", 1420, 800)       # titre : « Dynamique · Listen to yourself »

c4.personne(d, "client", 30, 200, "Client")
c4.frontiere(d, "svc", 260, 120, 660, 480, "Service de commande")    # [Système logiciel]
c4.container(d, "api", 300, 190, "API commande", "application", "valide et publie")
c4.base(d, "db", 300, 430, "Base de commandes", "PostgreSQL")
c4.container(d, "brk", 1000, 190, "Broker", "Kafka", "journal durable", externe=True)

c4.relation(d, "r1", "client", "api", "passe une commande", "HTTPS", n=1)
c4.relation(d, "r2", "api", "db", "lit l'état pour valider", "SQL", n=2, reponse=True)

c4.annotation(d, "risque", 290, 615, 400, 56, "✕ l'API n'écrit jamais en base", "sinon : dual write", genre="risque")
c4.legende(d, 30, 740)
```

Exemple complet : `outils/schemas/fiche_listen_to_yourself.py`.

**Style séquence** (dynamique avec lignes de vie, pour un protocole ou un échange long) :

```python
c4.personne(d, "u", 40, 70, "Voyageur", w=170, h=70)            # les participants en haut, alignés
c4.container(d, "a", 340, 70, "Assistant", "application", agent=True, w=200, h=70)
for e in ("u", "a"):
    c4.ligne_de_vie(d, e, 370)                                   # ligne pointillée jusqu'en bas
c4.message(d, "m1", "u", "a", 180, "demande un vol", "HTTPS", n=1)   # y = hauteur du message
c4.message(d, "m2", "a", "a", 230, "choisit un outil", n=2)          # même élément : boucle locale
c4.message(d, "m3", "a", "u", 300, "propose deux vols", n=3, reponse=True)
```

Espacer les messages d'au moins 40 px ; `decalage=` déplace une étiquette qui gêne.

### Les règles, et pourquoi

- **Titre « Type · périmètre · état »** (`c4.diagramme` le construit). L'état (« cible », « actuel ») s'ajoute quand la différence compte. Sans type dans le titre, le lecteur ne sait pas à quel zoom il regarde.
- **Un seul niveau d'abstraction par schéma.** Un diagramme de containers ne montre pas de composants. Les systèmes voisins y apparaissent en `externe=True`, comme contexte.
- **Chaque élément a un nom, un type entre crochets et, à partir du niveau containers, une technologie** (`[Container : PostgreSQL]`). La technologie est un produit, un langage ou un runtime (PostgreSQL, Kafka, Debezium, Java et Spring Boot, ou « application » si elle n'importe pas). Un mécanisme (« polling ou CDC ») va dans la description. Ajouter une phrase de responsabilité courte quand le nom ne suffit pas. Jamais de boîte « Backend » ou « Service » sans précision.
- **Chaque flèche va dans un seul sens et porte un verbe** : ce qui circule ou l'intention (« publie order.placed »), avec le protocole au niveau containers (`[HTTPS]`, `[Kafka]`). Une flèche sans verbe ne dit rien. Une réponse ou une lecture seule est en pointillé (`reponse=True`).
- **La flèche part de celui qui initie l'échange**, et le verbe dit ce qu'il fait. Un producteur « publie » vers le broker ; un consommateur Kafka « consomme » depuis le broker (c'est lui qui tire), et non « le broker livre ». Une application « lit » ou « écrit » vers sa base. La règle est la même partout : le lecteur n'a pas à deviner qui appelle qui.
- **En diagramme dynamique, les relations sont numérotées** (`n=1`, `n=2`…) sans trou. Le texte de l'article reprend exactement cette numérotation : l'étape 3 du texte est la flèche 3. Une étape peut ajouter une action locale du même élément (« puis les marque publiés »), jamais un échange avec un autre élément : un échange mérite sa flèche.
- **Le chemin que le pattern évite** peut se dessiner, une seule fois, avec `interdit=True` : rouge pointillé, préfixé par ✕, non numéroté. C'est souvent ce qui fait comprendre un pattern (publier en direct après le commit, pour l'outbox). L'annotation `risque` dit alors la conséquence, sans répéter le libellé de la flèche.
- **Ce qui n'est pas un élément C4 ne devient pas une boîte.** Une table, un topic interne, une file en mémoire se nomment dans le verbe ou la description (« écrit l'événement dans la table outbox »). Une transaction, une zone de confiance ou un réseau se montrent avec `c4.groupe` (le *group* de Structurizr), dont le nom dit ce qui est regroupé et, en dynamique, les relations concernées (« Une seule transaction : 1 et 2 »).
- **Les frontières portent un nom et un type** (`c4.frontiere`, `c4.noeud` pour le déploiement). Tout ce qui est dedans appartient au système. C'est souvent la frontière qui fait comprendre le pattern.
- **La couleur suit le type, jamais autre chose** (personne en rose, container en bleu-gris, container agent en indigo, stockage en ambre, composant en vert, externe en gris). La couleur n'est jamais le seul porteur de sens : le libellé entre crochets le dit aussi.
- **Les annotations restent hors du modèle** : un risque (`genre="risque"`) ou une remarque (`genre="note"`). Les placer hors des frontières, pour ne pas les confondre avec des éléments. La légende les nomme « Risque » et « Remarque » ; `legende=` (ou `c4.libelle_legende`) change ce libellé quand un mot plus précis existe. Une fiche pattern passe `legende="Ce que le pattern évite"` et `legende="Prix à payer"`.
- **Une flèche à double sens n'existe pas** : garder une seule flèche, partant de l'initiateur, et mettre la réponse dans le libellé (« envoie un CSR, reçoit un certificat »), ou en faire deux relations numérotées en dynamique.
- **Une description peut contenir `\n`** pour garder deux lignes voulues (« Prod : … » / « Test : … ») ; le reste est coupé automatiquement.
- **Une légende** (`c4.legende`), générée à partir des types, des traits et des groupes réellement utilisés.
- **Une seule phrase libre** (`d.text`, en italique, sous les annotations) peut résumer la garantie du pattern. Aucun autre texte libre : tout le reste est un élément, une relation, un groupe ou une annotation.
- **Dans l'article**, la légende en italique sous l'image commence par le type (« *Diagramme dynamique C4 : …* »), et le texte alternatif décrit les éléments puis les relations dans l'ordre des numéros.
- **Les acronymes sont expliqués** dans la description ou le texte, ou évités.

### Lisibilité

Le vérificateur ne voit pas les chevauchements, il faut regarder le rendu. Les étiquettes de flèches se gênent souvent : les placer à la main avec `pos=(x, y, largeur)`. Éviter les croisements de flèches en réorganisant les éléments plutôt qu'en ajoutant des coudes. Un schéma doit se lire à la largeur d'une page du site, sans zoom.

### Mise en page

- Les frontières épousent leur contenu : pas de grande zone vide dans un système.
- Les annotations s'alignent en une rangée sous le diagramme, chacune sous la partie qu'elle commente.
- L'ordre de lecture suit les numéros, de gauche à droite et de haut en bas autant que possible.

## 3. Vérifier

1. `python3 outils/schemas/verifier_c4.py <nom_du_module>` doit répondre `conforme`.
2. Rendre le SVG, puis l'aperçu PNG, et le regarder vraiment : pas d'étiquette coupée ni de chevauchement, numéros dans l'ordre de lecture.
   ```
   python3 -c "import sys; sys.path.insert(0,'outils/schemas'); import <nom> as m; m.d.save('static/img/schemas/<nom-avec-tirets>.drawio.svg')"
   ```
3. Dans l'article :
   - le texte alternatif décrit les éléments et les relations dans l'ordre des numéros ;
   - la légende en italique sous l'image commence par le type (« Diagramme dynamique C4 : … ») ;
   - les étapes numérotées du texte correspondent aux flèches.
4. `npm run build` : aucun lien ni image cassé.

## 4. Schémas existants

Beaucoup de schémas antérieurs à cette règle sont « non classés ». `python3 outils/schemas/verifier_c4.py` en donne la liste. Quand on touche à un de ces schémas, on le migre : on déclare son `TYPE_SCHEMA`, et s'il est technique, on le reconstruit avec `c4.py`. Une migration de masse se fait par lots, dans une PR dédiée, avec un contrôle visuel de chaque schéma.
