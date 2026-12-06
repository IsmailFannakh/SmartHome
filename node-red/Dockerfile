
FROM nodered/node-red:5.0.10

USER root

RUN mkdir -p /opt/smarthome && \
    chown -R node-red:node-red /opt/smarthome

USER node-red

WORKDIR /usr/src/node-red

COPY --chown=node-red:node-red package.json package-lock.json /opt/smarthome/

RUN cd /opt/smarthome && npm ci --omit=dev

ENV NODE_PATH=/opt/smarthome/node_modules

COPY --chown=node-red:node-red flows.json /opt/smarthome/flows.json

COPY --chown=node-red:node-red init.sh /opt/smarthome/init.sh

ENTRYPOINT ["/bin/sh", "/opt/smarthome/init.sh"]
