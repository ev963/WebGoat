FROM tomcat:9.0.98-jdk8

RUN apt-get update && apt-get install -y dnsutils bash nano && rm -rf /var/lib/apt/lists/*

COPY web.xml /usr/local/tomcat/conf/web.xml
COPY context.xml /usr/local/tomcat/conf/context.xml

RUN mkdir -p /usr/local/tomcat/webapps/ROOT
COPY index.jsp /usr/local/tomcat/webapps/ROOT/index.jsp

RUN mkdir -p tomcat/webapps/ROOT/WEB-INF/lib
COPY commons-collections-3.1.jar /usr/local/tomcat/webapps/ROOT/WEB-INF/lib/commons-collections-3.1.jar
COPY commons-beanutils-1.9.2.jar /usr/local/tomcat/webapps/ROOT/WEB-INF/lib/commons-beanutils-1.9.2.jar
COPY commons-logging-1.2.jar /usr/local/tomcat/webapps/ROOT/WEB-INF/lib/commons-logging-1.2.jar

#debug
COPY ysoserial-all.jar /usr/local/tomcat/work/Catalina/localhost/ROOT/ysoserial-all.jar
COPY Deserialize.java /usr/local/tomcat/work/Catalina/localhost/ROOT/Deserialize.java

COPY server.xml /usr/local/tomcat/conf/server.xml

EXPOSE 4005

CMD ["catalina.sh","run"]
