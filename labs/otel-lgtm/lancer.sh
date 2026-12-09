#!/usr/bin/env bash
# Construit l'application, télécharge l'agent Java OpenTelemetry si besoin,
# puis démarre pricing-service, booking-service et notification-service en arrière-plan.
set -euo pipefail
cd "$(dirname "$0")"

AGENT_VERSION=2.34.0
if [ ! -f opentelemetry-javaagent.jar ]; then
  curl -sSfL -o opentelemetry-javaagent.jar \
    "https://github.com/open-telemetry/opentelemetry-java-instrumentation/releases/download/v${AGENT_VERSION}/opentelemetry-javaagent.jar"
fi
[ -f demo-app/target/otel-demo-0.1.0.jar ] || (cd demo-app && mvn -q -DskipTests package)

mkdir -p logs
for role in pricing booking notification; do
  OTEL_SERVICE_NAME="${role}-service" \
  OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318 \
  OTEL_RESOURCE_ATTRIBUTES=service.namespace=voyage,deployment.environment.name=lab \
  OTEL_METRIC_EXPORT_INTERVAL=5000 \
  OTEL_JAVA_DISABLED_RESOURCE_PROVIDERS=io.opentelemetry.instrumentation.resources.ProcessResourceProvider \
  nohup java -javaagent:opentelemetry-javaagent.jar -jar demo-app/target/otel-demo-0.1.0.jar \
    --spring.profiles.active="$role" > "logs/${role}.log" 2>&1 &
  echo $! > "logs/${role}.pid"
  echo "${role}-service démarré (pid $!)"
done
echo "Attendre une quinzaine de secondes, puis lancer ./charge.sh"
