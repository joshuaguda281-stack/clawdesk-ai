#!/bin/sh
export PATH=/tmp/n24/node_modules/.bin:$PATH HOME=/tmp/ochome
cd /tmp/oc
./node_modules/.bin/openclaw agent --local --session-id clawdesk-demo-final --message "Please book a Signature cut for Jamie on 2030-06-03 at 09:00 UTC. Check the salon's saved availability first." --timeout 120 --json > /tmp/oc/final-run.json 2>&1
echo EXIT $? >> /tmp/oc/final-run.json
