source env.sh
kubectl delete deployment sax-admin-server
kubectl delete job/data-loader-7b
kubectl delete deployment sax-http
kubectl apply -f manifests/saxml-admin-server.yaml
kubectl get deployment
kubectl delete deployment sax-model-server-v5e-2x2
kubectl apply -f manifests/saxml-model-server-2x2.yaml
sleep 6
kubectl logs deployment/sax-model-server-v5e-2x2
kubectl get deployment
kubectl apply -f manifests/saxml-http.yaml
kubectl get deployment
kubectl apply -f manifests/job-7b.yaml
kubectl wait --for=condition=complete --timeout=1000s job/data-loader-7b
kubectl get job/data-loader-7b
kubectl logs --follow job/data-loader-7b
pkill -f kubectl
source env.sh && kubectl port-forward service/sax-http-svc ${GEMMA_PORT}:${GEMMA_PORT} &
sleep 12
source env.sh && curl --request POST \
    --header "Content-type: application/json" \
    -s \
    localhost:${GEMMA_PORT}/publish \
    --data \
    '{
        "model": "/sax/test/gemma7bfp16",
        "model_path": "saxml.server.pax.lm.params.gemma.Gemma7BFP16",
        "checkpoint": "gs://poc-mj-474517-checkpoints-bucket/gemma_7b-it/checkpoint_00000000",
        "replicas": "1"
    }'
pkill -f kubectl
kubectl logs deployment/sax-model-server-v5e-2x2
