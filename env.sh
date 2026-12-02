export MSYS2_ARG_CONV_EXCL="*"
LAB3_TF="$(dirname "${BASH_SOURCE[0]}")/terraform"
export INGEST_URL=$(terraform -chdir="$LAB3_TF" output -raw ingest_url)
export API_URL=$(terraform -chdir="$LAB3_TF" output -raw api_url)
export API_KEY=$(terraform -chdir="$LAB3_TF" output -raw api_key)
export QUEUE_URL=$(terraform -chdir="$LAB3_TF" output -raw queue_url)
export DLQ_URL=$(terraform -chdir="$LAB3_TF" output -raw dlq_url)
echo "INGEST_URL=$INGEST_URL"
echo "API_URL=$API_URL"
echo "QUEUE_URL=$QUEUE_URL"
echo "DLQ_URL=$DLQ_URL"
