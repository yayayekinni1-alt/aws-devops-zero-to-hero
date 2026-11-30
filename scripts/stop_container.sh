#!/bin/bash
set -e

# Stop the running container (if any)
CONTAINERID=$(docker ps | awk 'NR==2 { print $1 }')
docker stop $CONTAINERID
docker rm $CONTAINERID
CONTAINER_IMAGE=$(docker images | awk 'NR==2 {print $1}')
docker rmi $CONTAINER_IMAGE 

