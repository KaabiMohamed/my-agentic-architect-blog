---
title: "OpenTelemetry : la fiche réécrite autour du bon grain des spans"
authors: mohamed
tags: [fiabilite, integration]
---

La fiche [OpenTelemetry, de zéro à hero](/docs/fiabilite-evals/opentelemetry) est réécrite autour d'une question qui revient vite : faut-il un span par étape, ou un span par étape dans l'étape ?

<!-- truncate -->

La réponse traverse maintenant toute la fiche. Les concepts distinguent span, attribut et événement. La trace du lab sert d'exemple du bon grain : six spans pour trois services. Le niveau 2 donne la règle, [combien de spans](/docs/fiabilite-evals/opentelemetry#combien-de-spans-) : un span par entrée, par appel qui sort et par étape métier qui peut être lente ou échouer seule, le reste en attributs et en événements. Il ajoute le cas des frameworks d'intégration : Spring Integration trace trop fin par défaut, Spring WS ne trace rien. Le niveau 7 sépare les deux leviers du coût, moins de spans ou moins de traces. Quatre pièges rejoignent la liste, dont le texte d'exception qui fait sortir la donnée métier dans la trace.
