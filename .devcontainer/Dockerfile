FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04
# Java 25 (Eclipse Temurin), exigido pelo Metabase
COPY --from=eclipse-temurin:25-jre /opt/java/openjdk /opt/java/openjdk
ENV JAVA_HOME=/opt/java/openjdk
ENV PATH="${JAVA_HOME}/bin:${PATH}"
RUN apt-get update && apt-get install -y --no-install-recommends socat curl python3 fontconfig fonts-dejavu-core \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /opt/metabase \
 && curl -fL --retry 3 -o /opt/metabase/metabase.jar https://downloads.metabase.com/v0.65.12.x/metabase.jar \
 && chmod 644 /opt/metabase/metabase.jar
