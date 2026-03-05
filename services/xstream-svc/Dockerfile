FROM debian:trixie-slim

WORKDIR /work

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      default-jdk \
      maven \
      dnsutils \
      ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY app/pom.xml .
COPY app/src ./src

RUN mvn -DskipTests package

ENV JAVA_TOOL_OPTIONS="\
--add-opens=java.base/java.lang=ALL-UNNAMED \
--add-opens=java.base/java.util=ALL-UNNAMED \
--add-opens=java.base/java.lang.reflect=ALL-UNNAMED \
--add-opens=java.desktop/java.beans=ALL-UNNAMED"

EXPOSE 4001

ENTRYPOINT ["java","-jar","/work/target/xstream-svc-1.0.0.jar"]
