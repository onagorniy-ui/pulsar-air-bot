#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${PROJECT_ID:-vm-fb-bot}"
ZONE="${ZONE:-us-central1-a}"
VM_NAME="${VM_NAME:-pulsar-air-bot-vm}"

echo "============================================================"
echo "  Google Cloud VM для Pulsar Air Bot"
echo "============================================================"
echo "  Project: $PROJECT_ID"
echo "  Zone:    $ZONE"
echo "  VM Name: $VM_NAME"
echo ""

STATUS="$(gcloud compute instances describe "$VM_NAME" \
    --project="$PROJECT_ID" \
    --zone="$ZONE" \
    --format="value(status)" 2>/dev/null || true)"

if [ "$STATUS" = "TERMINATED" ] || [ "$STATUS" = "STOPPED" ]; then
    echo "[INFO] VM '$VM_NAME' існує у стані $STATUS. Запускаємо..."
    gcloud compute instances start "$VM_NAME" \
        --project="$PROJECT_ID" \
        --zone="$ZONE"
elif [ "$STATUS" = "RUNNING" ]; then
    echo "[INFO] VM '$VM_NAME' вже запущена (RUNNING)."
elif [ -z "$STATUS" ]; then
    echo "[INFO] Створюємо Always Free VM '$VM_NAME' (e2-micro, 20GB pd-standard, Ubuntu 24.04 LTS)..."
    gcloud compute instances create "$VM_NAME" \
        --project="$PROJECT_ID" \
        --zone="$ZONE" \
        --machine-type=e2-micro \
        --boot-disk-size=20GB \
        --boot-disk-type=pd-standard \
        --image-family=ubuntu-2404-lts-amd64 \
        --image-project=ubuntu-os-cloud \
        --tags=pulsar-air-bot
else
    echo "[INFO] Поточний стан VM '$VM_NAME': $STATUS"
fi

FINAL_STATUS="$(gcloud compute instances describe "$VM_NAME" \
    --project="$PROJECT_ID" \
    --zone="$ZONE" \
    --format="value(status)")"

EXTERNAL_IP="$(gcloud compute instances describe "$VM_NAME" \
    --project="$PROJECT_ID" \
    --zone="$ZONE" \
    --format="value(networkInterfaces[0].accessConfigs[0].natIP)" 2>/dev/null || true)"

echo ""
echo "============================================================"
echo "  Статус VM:   $FINAL_STATUS"
echo "  Зовнішній IP: ${EXTERNAL_IP:-не призначено}"
echo "============================================================"
echo ""
echo "Підключитися по SSH:"
echo "  gcloud compute ssh $VM_NAME --project=$PROJECT_ID --zone=$ZONE"
echo ""
