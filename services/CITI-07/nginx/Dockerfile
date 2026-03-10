FROM nginx:alpine

RUN apk add --no-cache nginx-module-njs

RUN echo -n "CitAPI-Production" > /tmp/citapi_tenant_alias
RUN echo -n "http://catalog_api:8081/catalog/policy" > /tmp/citapi_source_registry
RUN chmod 777 /tmp/citapi_tenant_alias /tmp/citapi_source_registry

COPY html /html
COPY nginx.conf /etc/nginx/nginx.conf
COPY conf.d/ /etc/nginx/conf.d/

