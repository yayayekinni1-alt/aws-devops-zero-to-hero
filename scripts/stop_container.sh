#!/bin/bash
set -e

# Stop the running container (if any)
CONTAINER_ID=$(docker ps | awk 'NR==2 {print $1}')
if [ -n "$CONTAINER_ID" ]; then
echo "Found a container: $CONTAINER_ID"
docker rm -f $CONTAINER_ID
else
echo "No running containers"
fi
CONTAINER_IM=$(docker images | awk 'NR==2 {print $1}')
if [ -n "$CONTAINER_IM" ]; then
echo "Found an Image: $CONTAINER_IM"
docker rmi -f $CONTAINER_IM
else
echo "No Images Found"
fi
