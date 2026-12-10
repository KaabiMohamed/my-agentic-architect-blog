# Lab OpenTelemetry avec Grafana LGTM

Lab qui accompagne l'article [OpenTelemetry, de zéro à hero](../../docs/fiabilite-evals/opentelemetry.md).

Trois services Spring Boot simulent une réservation de voyage :

| Service | Port | Rôle |
| --- | --- | --- |
| `booking-service` | 8081 | reçoit `POST /bookings`, reprice l'offre auprès du pricing, publie sur Kafka |
| `pricing-service` | 8082 | renvoie un prix ; 5 % de réponses lentes (2,5 s), 5 % de pannes (503), 10 % de prix modifiés |
| `notification-service` | 8083 | consomme `booking.confirmed` et « notifie » le voyageur |

L'agent Java OpenTelemetry instrumente HTTP, Kafka et les logs. Le span `booking.reprice`, l'événement `price_changed` et la métrique `bookings` sont écrits à la main dans `BookingController`.

Le backend est l'image `grafana/otel-lgtm` : un Collector OpenTelemetry, Tempo (traces), Loki (logs), Prometheus (métriques), Pyroscope (profils) et Grafana, dans un seul conteneur. Elle est faite pour le développement et la démonstration, pas pour la production.

## Prérequis

- Docker avec Compose
- Java 21 et Maven
- `curl`

## Démarrer

```bash
docker compose up -d          # Grafana sur http://localhost:3000, OTLP sur 4317 et 4318, Kafka sur 9092
./lancer.sh                   # build, téléchargement de l'agent 2.34.0, démarrage des trois services
./charge.sh 120               # 2 minutes de trafic
```

Ouvrir ensuite Grafana sur <http://localhost:3000> (accès anonyme), menu **Explore** :

| Source | Requête de départ |
| --- | --- |
| Tempo | `{ resource.service.name = "notification-service" }` : traces qui vont jusqu'à Kafka |
| Tempo | `{ span:name = "booking.reprice" && status = error }` : pannes du pricing |
| Tempo | `{ event:name = "price_changed" }` : prix modifiés |
| Tempo | `{ span:name = "POST /bookings" && duration > 2s }` : réservations lentes |
| Prometheus | `sum by (booking_outcome) (rate(bookings_total[1m]))` |
| Loki | `{service_name="booking-service"} \|= "PNR"` |

L'onglet **Service Graph** de Tempo affiche la carte des services, et le dashboard **RED Metrics** est préinstallé.

## Arrêter

```bash
./arreter.sh
docker compose down
```

## Réglages de l'agent

`lancer.sh` passe la configuration par variables d'environnement standard :

| Variable | Valeur | Effet |
| --- | --- | --- |
| `OTEL_SERVICE_NAME` | `booking-service`… | nom du service dans toutes les vues |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://localhost:4318` | export OTLP/HTTP vers le Collector de l'image LGTM |
| `OTEL_RESOURCE_ATTRIBUTES` | `service.namespace=voyage,deployment.environment.name=lab` | attributs communs à toute la télémétrie du service |
| `OTEL_METRIC_EXPORT_INTERVAL` | `5000` | métriques exportées toutes les 5 s au lieu de 60 s, pour le lab |
| `OTEL_JAVA_DISABLED_RESOURCE_PROVIDERS` | `…ProcessResourceProvider` | n'exporte pas la ligne de commande du processus (`process.command_args`), qui peut contenir des chemins ou des secrets |
