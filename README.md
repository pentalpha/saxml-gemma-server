# Configuração de Gemma usando SAXML

Configuração de deploy de endpoints de modelos da família Gemma

## Requisitos

Arquivo ".env" com as seguintes chaves:
- PROJECT_ID=[GCP_PROJECT_ID]
- LOCATION=...
- CLUSTER_NAME=...
- ADMIN_BUCKET_NAME=[GCP_PROJECT_ID]-admin-bucket
- CHECKPOINTS_BUCKET_NAME=[GCP_PROJECT_ID]-checkpoints-bucket
- NETWORK=...
- SUBNETWORK=...
- SERVICE_ACCOUNT=...
- KAGGLE_API_TOKEN=...
- GEMMA_PORT=...

Arquivo de Kaggle Legacy API "kaggle.json" no seguinte formato:
```json
{"username":"[username]","key":"[legacy_key]"}
```

## Configuração e Deploy

```sh
chmod +x *.sh
mkdir -p logs
./create_env.sh
./config_kubernetes.sh > logs/config_kubernetes.log
./config_kaggle.sh
./deploy.sh > logs/deploy.log
```

## Testar Endpoint

```sh
pkill -f kubectl
source env.sh && kubectl port-forward service/sax-http-svc ${GEMMA_PORT}:${GEMMA_PORT} &
sleep 6
python test.py
pkill -f kubectl
```