
#!/bin/sh
set -e

if [ ! -f /data/.smarthome_initialized ]; then

    if [ ! -f /data/flows_cred.json ] && [ ! -f /data/.config.nodes.json ]; then
        echo "Initializing SmartHome..."

        cp /opt/smarthome/flows.json /data/flows.json
        cp /opt/smarthome/package.json /data/
        cp /opt/smarthome/package-lock.json /data/
        cp -R /opt/smarthome/node_modules /data/
    else
        echo "Existing Node-RED configuration preserved."
    fi

    touch /data/.smarthome_initialized
fi

exec /usr/src/node-red/entrypoint.sh "$@"
