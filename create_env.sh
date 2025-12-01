#!/bin/bash
source ./env.sh && gcloud container clusters create ${CLUSTER_NAME} \
    --enable-ip-alias \
    --machine-type=e2-standard-4 \
    --num-nodes=2 \
    --release-channel=rapid \
    --workload-pool=${PROJECT_ID}.svc.id.goog \
    --location=${LOCATION} \
    --network=${NETWORK} --subnetwork=${SUBNETWORK} \
    --service-account=${SERVICE_ACCOUNT}
source ./env.sh && gcloud container node-pools create tpu-v5e-2x2 \
    --cluster=${CLUSTER_NAME} --machine-type=ct5lp-hightpu-4t \
    --num-nodes=1 \
    --location=${LOCATION} \
    --service-account=${SERVICE_ACCOUNT}
source ./env.sh && gcloud storage buckets create gs://${ADMIN_BUCKET_NAME}
source ./env.sh && gcloud storage buckets create gs://${CHECKPOINTS_BUCKET_NAME}