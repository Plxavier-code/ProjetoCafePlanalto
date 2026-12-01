FROM nginx:1.27-alpine
RUN apk add --no-cache iproute2 iputils curl bind-tools
COPY default.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html