---
title: "OpenTelemetry : combien de spans pour une requête ?"
authors: mohamed
tags: [fiabilite, integration]
---

La fiche [OpenTelemetry, de zéro à hero](/docs/fiabilite-evals/opentelemetry#combien-de-spans-) répond maintenant à une question qui revient vite : faut-il un span par étape, ou un span par étape dans l'étape ?

<!-- truncate -->

La réponse, tirée des pratiques (spécification OpenTelemetry, Dapper, Honeycomb) : un span par entrée, par appel qui sort et par étape métier qui peut être lente ou échouer seule ; le reste en attributs et en événements. Avec le cas des frameworks d'intégration : Spring Integration trace trop fin par défaut, Spring WS ne trace rien. Deux pièges rejoignent la liste, dont le texte d'exception qui fait sortir la donnée métier dans la trace.
