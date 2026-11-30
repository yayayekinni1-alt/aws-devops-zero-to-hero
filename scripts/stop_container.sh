#!/bin/bash
set -e

# Stop the running container (if any)
CONTAINERID=$(docker ps | awk 'NR==2 { print $1 }')
docker stop #!/bin/bash
set -e

# Get first running container ID
CONTAINERID=$(docker ps -q | head -n1)

if [ -n "$CONTAINERID" ]; then
    echo "Stopping container: $CONTAINERID"
    docker stop "$CONTAINERID"
    docker rm "$CONTAINERID"
else
    echo "No running containers found"
fi

# Get first image name
CONTAINER_IMAGE=$(docker images --format "{{.Repository}}:{{.Tag}}" | sed -n '2p')

if [ -n "$CONTAINER_IMAGE" ] && [ "$CONTAINER_IMAGE" != "<none>:<none>" ]; then
    echo "Removing image: $CONTAINER_IMAGE"
    docker rmi -f "$CONTAINER_IMAGE"
else
    echo "No valid image to remove"
fi

echo "Done!"
$CONTAINERID
docker rm -f $CONTAINERID
CONTAINER_IMAGE=$(docker images | awk 'NR==2 {print $1}')
docker rmi -f $CONTAINER_IMAGE 

