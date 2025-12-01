source ./env.sh && gcloud container clusters get-credentials ${CLUSTER_NAME} --location=${LOCATION}
kubectl delete secret kaggle-secret
kubectl create secret generic kaggle-secret \
    --from-file=kaggle.json
#show contents of the secret to verify
#kubectl get secret kaggle-secret -o jsonpath="{.data.kaggle\.json}" | base64 --decode