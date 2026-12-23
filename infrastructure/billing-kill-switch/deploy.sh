#!/usr/bin/env bash
# Installs a monthly budget with email alerts and a billing kill switch on one project.
# Usage: deploy.sh PROJECT_ID [BUDGET_USD]   for example: deploy.sh gamer-nt 10
# Rerunning is safe: existing resources are kept and the function is redeployed.
set -euo pipefail

PROJECT_ID="$1"
BUDGET_USD="${2:-10}"
BILLING_ACCOUNT="${BILLING_ACCOUNT:-01A44D-0A06F9-E3C5EA}"
REGION="${REGION:-us-central1}"
TOPIC="billing-budget-alerts"
FUNCTION="billing-kill-switch"
SERVICE_ACCOUNT="${FUNCTION}@${PROJECT_ID}.iam.gserviceaccount.com"
BUDGET_NAME="${PROJECT_ID} \$${BUDGET_USD} hard cap"
SOURCE_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NUMBER="$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')"

gcloud services enable billingbudgets.googleapis.com cloudbilling.googleapis.com \
  pubsub.googleapis.com cloudfunctions.googleapis.com run.googleapis.com \
  cloudbuild.googleapis.com eventarc.googleapis.com artifactregistry.googleapis.com \
  --project="$PROJECT_ID"

gcloud iam service-accounts describe "$SERVICE_ACCOUNT" --project="$PROJECT_ID" >/dev/null 2>&1 ||
  gcloud iam service-accounts create "$FUNCTION" --project="$PROJECT_ID" \
    --display-name="Disables billing when the budget is spent"
# Project Billing Manager can unlink billing; Browser lets the function read billing info.
for role in roles/billing.projectManager roles/browser; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$SERVICE_ACCOUNT" \
    --role="$role" --condition=None --quiet >/dev/null
done

gcloud pubsub topics describe "$TOPIC" --project="$PROJECT_ID" >/dev/null 2>&1 ||
  gcloud pubsub topics create "$TOPIC" --project="$PROJECT_ID"

gcloud functions deploy "$FUNCTION" --gen2 --project="$PROJECT_ID" --region="$REGION" \
  --runtime=python312 --source="$SOURCE_DIR" --entry-point=stop_billing \
  --trigger-topic="$TOPIC" --service-account="$SERVICE_ACCOUNT" \
  --trigger-service-account="$SERVICE_ACCOUNT" --set-env-vars="PROJECT_ID=$PROJECT_ID,DRY_RUN=${DRY_RUN:-false}" \
  --max-instances=1 --memory=256Mi --no-allow-unauthenticated --quiet
# Eventarc invokes the function as SERVICE_ACCOUNT, so that account needs run.invoker.
gcloud run services add-iam-policy-binding "$FUNCTION" --project="$PROJECT_ID" --region="$REGION" \
  --member="serviceAccount:$SERVICE_ACCOUNT" --role=roles/run.invoker --quiet >/dev/null

# Budget emails go to the billing account admins at 50%, 90% and 100% of actual spend.
if ! gcloud billing budgets list --billing-account="$BILLING_ACCOUNT" --billing-project="$PROJECT_ID" \
  --format='value(displayName)' | grep -qxF "$BUDGET_NAME"; then
  gcloud billing budgets create --billing-account="$BILLING_ACCOUNT" --billing-project="$PROJECT_ID" \
    --display-name="$BUDGET_NAME" --budget-amount="${BUDGET_USD}USD" \
    --filter-projects="projects/$PROJECT_NUMBER" --calendar-period=month \
    --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 --threshold-rule=percent=1.0 \
    --notifications-rule-pubsub-topic="projects/$PROJECT_ID/topics/$TOPIC"
fi
