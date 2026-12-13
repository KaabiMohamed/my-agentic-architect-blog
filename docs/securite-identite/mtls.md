---
title: mTLS (mutual TLS)
sidebar_label: mTLS
sidebar_position: 1
description: "Keystore, truststore, CA, rotation : comment le mTLS authentifie les machines entre elles, et ce qu'il ne fait pas."
---

# mTLS (mutual TLS)

Le mTLS (mutual TLS) est une connexion TLS où les deux côtés présentent un certificat : le serveur prouve son identité, et le client aussi, avant l'envoi de la moindre requête.

:::tip En bref
- Chaque côté a un keystore pour prouver qui il est et un truststore pour vérifier l'autre ; une CA relie les deux.
- L'authentification se joue pendant le handshake TLS ; aucune clé privée ne circule.
- Authentifier n'est pas autoriser : l'application doit encore vérifier les droits de l'identité présentée.
- Le mTLS supprime les secrets partagés, mais les remplace par un cycle de vie de certificats à automatiser.
- Trois décisions d'architecture : qui émet et renouvelle les certificats, où le mTLS se termine, comment une identité authentifiée devient un droit d'appeler.
:::

## Définition

En HTTPS classique, seul le serveur prouve son identité. Le client reste anonyme au niveau du réseau et s'identifie ensuite avec un mot de passe ou un token. Le mTLS exige aussi un certificat du client : son identité est établie dès la connexion.

C'est le mécanisme de base de l'authentification entre machines : services, gateways et agents.

## Keystore et truststore

Chaque côté possède une clé privée, qui ne quitte jamais sa machine, et un certificat public qui atteste « cette clé appartient à l'application X ». Deux magasins les rangent.

| | Keystore | Truststore |
|---|---|---|
| Question | qui suis-je ? | à qui est-ce que je fais confiance ? |
| Contenu | ma clé privée et mon certificat | les certificats des CA que j'accepte |
| Secret ? | oui | non, mais protégé en écriture |
| En cas de vol | un tiers peut se faire passer pour moi | rien de grave |
| En cas de modification | je ne peux plus prouver mon identité | j'accepte quelqu'un que je ne devrais pas |

:::note Analogie
Le keystore est le passeport, détenu par son seul titulaire ; le truststore est la liste des pays dont le douanier accepte les passeports.
:::

Keystore et truststore utilisent les mêmes formats, seul le contenu diffère : PEM (texte, courant hors Java et dans Kubernetes), PKCS12 (binaire, standard multi-langage) ou JKS (historique Java). Le choix suit l'outillage, pas l'architecture.

## La Certificate Authority (CA)

Une Certificate Authority (CA) est l'organisme en qui tout le monde a confiance pour attester qu'un certificat appartient bien à celui qu'il prétend. Elle vérifie la demande, signe le certificat avec sa propre clé privée et le révoque s'il est compromis.

Un serveur n'a donc pas à connaître le certificat de chaque client. Le certificat de la CA dans son truststore suffit : tout certificat qu'elle a signé est reconnu, y compris ceux émis plus tard.

:::note Analogie
La CA est la préfecture qui délivre les passeports : le douanier ne connaît pas chaque voyageur, il sait reconnaître un passeport authentique.
:::

- **CA privée** : pour le mTLS entre applications, la CA est interne à l'entreprise. Le but est d'accepter ses propres applications, pas tout internet.
- **root CA** : toute la confiance repose sur sa clé privée ; elle est tenue hors ligne.
- **issuing CA** : signée par la root CA, elle fait le travail quotidien d'émission.

## Le handshake

L'authentification se joue pendant le handshake TLS, avant tout échange de données applicatives.

[![Diagramme dynamique C4 en style séquence entre le client, le serveur (TLS termination) et l'application serveur. Handshake TLS : 1, le client ouvre la connexion ; 2, le serveur envoie son certificat et une CertificateRequest ; 3, le client vérifie le serveur ; 4, le client envoie son certificat et la preuve signée CertificateVerify ; 5, le serveur vérifie le client ; 6, la session TLS est établie. Appel : 7, le client envoie la requête chiffrée ; 8, le serveur la transmet à l'application avec l'identité du certificat ; 9, l'application vérifie que cette identité a le droit d'appeler ; 10 et 11, la réponse revient au client. Annotations : si 3 ou 5 échoue, la connexion est coupée ; si 9 échoue, refus HTTP 403](/img/schemas/mtls-sequence.drawio.svg)](pathname:///img/schemas/mtls-sequence.drawio.svg)

*Diagramme dynamique C4 : la séquence complète, le handshake mutuel, puis la requête et la vérification des droits.*

- **Étape 4, le cœur du mécanisme** : le client signe un morceau de l'échange avec sa clé privée. Il prouve ainsi qu'il possède la clé, et pas seulement une copie du certificat. Aucune clé privée ne circule.
- **Étape 9, souvent oubliée** : authentifier n'est pas autoriser. Si la CA signe les certificats de cinquante applications, les cinquante passent le handshake. L'application doit encore lire l'identité portée par le certificat et vérifier qu'elle a le droit de faire cet appel.

## En production

En production, aucun certificat n'est fabriqué à la main. Une plateforme les signe à la demande des services, par API, et un agent les renouvelle.

[![Diagramme de containers C4 du mTLS en production. Éléments : la root CA externe (HSM, clé offline) ; la plateforme PKI (Vault PKI, Infisical, AWS Private CA…) avec l'issuing CA, les policies, l'inventory et audit et la revocation (CRL, OCSP) ; le système externe workload identity (Kubernetes service account, IAM role) ; dans le service client et le service serveur, un certificate agent (cert-manager, SPIRE…), l'application, un keystore et un truststore. Relations : la root CA signe l'issuing CA puis repasse offline ; chaque certificate agent prouve sa workload identity, envoie un CSR (clé publique seule) à l'issuing CA et reçoit un certificat short-lived, puis écrit clé et certificat dans son keystore ; l'application cliente appelle l'application serveur en mTLS](/img/schemas/mtls-production.drawio.svg)](pathname:///img/schemas/mtls-production.drawio.svg)

*Diagramme de containers C4 : des certificats émis et renouvelés par une plateforme, sans intervention humaine.*

Trois points distinguent cette approche d'une installation manuelle :

1. **La clé privée est générée sur place.** Seule la clé publique part vers la plateforme, qui ne voit jamais les clés des services.
2. **L'identité de départ vient de l'infrastructure** (la *workload identity* : service account Kubernetes, rôle cloud). Sans elle, il faudrait un secret pour obtenir un secret.
3. **Les certificats durent peu**, de quelques heures à quelques semaines. Un certificat volé expire vite, ce qui rend la révocation moins critique.

### Outils

| Rôle | Outils |
|---|---|
| issuing CA pilotée par API (politiques, inventaire, alertes d'expiration) | secrets engine PKI de HashiCorp Vault, Certificate Manager d'Infisical |
| issuing CA managée dans le cloud | AWS Private CA, Google CAS |
| agent d'émission et de renouvellement | cert-manager, SPIRE |

:::caution Secrets manager n'est pas PKI
Déposer un fichier keystore dans un secrets manager n'est pas une gestion centralisée des certificats. C'est un secret statique qu'il faudra encore renouveler à la main.
:::

## La rotation

| Niveau | Fréquence | Procédure |
|---|---|---|
| Certificat d'un service | automatique, bien avant l'expiration | l'agent génère une nouvelle clé et obtient un nouveau certificat ; l'application fait un *hot reload*, sans redémarrer. L'autre côté n'a rien à faire : il fait confiance à la CA, pas au certificat. |
| issuing CA | rare ; c'est là que la production casse | distribuer la nouvelle CA dans tous les truststores, à côté de l'ancienne, **avant** d'émettre depuis elle ; retirer l'ancienne quand ses certificats ont expiré. Dans l'ordre inverse, un service renouvelé n'est plus reconnu par ceux dont le truststore n'est pas à jour. |
| root CA | une fois tous les dix à vingt ans | même logique que pour l'issuing CA |

### Ce qui casse en pratique

- **Le renouvellement échoue en silence**, et on le découvre le jour de l'expiration. Parade : surveiller la date d'expiration de chaque certificat, indépendamment de l'agent.
- **L'application ne recharge pas** : le fichier est à jour, mais le processus garde l'ancien certificat en mémoire.
- **Un partenaire fait du certificate pinning** au lieu de faire confiance à la CA : chaque renouvellement devient un projet à deux.

### Partenaires externes

Chez un partenaire externe, aucun agent ne peut être installé. Les certificats durent alors plus longtemps, et le renouvellement se planifie au calendrier, avec une période où l'ancien et le nouveau certificat sont acceptés ensemble.

## Où terminer le mTLS

| | Dans l'application | Devant l'application |
|---|---|---|
| Qui fait le handshake | le serveur embarqué | une API gateway, un ingress ou un service mesh |
| Où sont les magasins | dans l'application | dans la gateway |
| Comment l'application connaît l'appelant | elle lit le certificat | la gateway transmet l'identité dans un header |
| Rechargement d'un certificat renouvelé | à vérifier pour chaque framework et chaque serveur embarqué | en général natif (ingress, service mesh) |

Un critère tranche souvent : **le composant qui termine le mTLS sait-il recharger un certificat à chaud ?** Avec des certificats de quelques heures, un composant qui exige un redémarrage pour lire le nouveau certificat transforme chaque rotation en incident potentiel.

:::caution Header de confiance
Dans la seconde variante, le header n'est fiable que si la gateway efface toute valeur envoyée par l'appelant et si l'application est injoignable autrement. Sinon, n'importe qui peut écrire le header lui-même.
:::

## mTLS et agents

Le mTLS identifie un service ; il ne dit rien de l'utilisateur au nom duquel un agent agit. Entre agents, les deux mécanismes se complètent :

| Mécanisme | Ce qu'il établit |
|---|---|
| mTLS | quel service appelle |
| token OAuth2 | ce que l'utilisateur a délégué |

Une Agent Card [A2A](../protocoles/a2a.md) peut exiger le mTLS à côté d'OAuth2.

## Voir aussi

- [A2A (Agent2Agent)](../protocoles/a2a.md)
- [Assistant de voyage : sécurité](../cas-usage-voyage/securite.md)
- [Carte des sujets](../parcours/carte-des-sujets.md) : sujets 10 (sécurité et autorisation MCP) et 17 (identité des agents)

## Sources

- [RFC 8446 : TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [RFC 9440 : Client-Cert HTTP Header Field](https://www.rfc-editor.org/rfc/rfc9440)
- [What is mutual TLS (mTLS)? (Cloudflare)](https://www.cloudflare.com/learning/access-management/what-is-mutual-tls/)
- [PKI secrets engine : considerations (HashiCorp Vault)](https://developer.hashicorp.com/vault/docs/secrets/pki/considerations)
- [PKI secrets engine : rotation primitives (HashiCorp Vault)](https://developer.hashicorp.com/vault/docs/secrets/pki/rotation-primitives)
- [Certificate Manager : private CA (Infisical)](https://infisical.com/docs/documentation/platform/pki/ca/private-ca)
