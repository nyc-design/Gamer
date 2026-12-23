# Billing kill switch

Google Cloud budgets only send alerts; they never stop spending. Agents provision GPU VMs on their own, so each project also gets a hard breaker. A Cloud Run function unlinks the project from its billing account once the month's cost reaches the budget.

Installed on `gamer-nt` and `coder-nt` with a budget of $10 per calendar month each (December 17, 2026).

## How it works

1. A budget named `<project> $10 hard cap` covers only that project. It emails the billing account admins at 50%, 90% and 100% of actual spend.
2. The same budget publishes its current cost to the Pub/Sub topic `billing-budget-alerts` in the project, several times a day.
3. Eventarc delivers each message to the function `billing-kill-switch` (region `us-central1`). The function runs as the service account `billing-kill-switch@<project>.iam.gserviceaccount.com`, which holds Project Billing Manager and Browser on the project.
4. `main.py` compares `costAmount` with `budgetAmount`. When the cost is at or over the budget, it sets the project's billing account to empty.

## Limits

- Billing data reaches budgets several hours late, so a project can overshoot $10 before the switch fires. Keep `--max-run-duration` on GPU VMs as the first line of defence.
- Unlinking billing stops every paid service in the project. Google may delete resources such as VMs and disks if billing stays off.
- The cost is net of credits (the budget default), so it measures what is actually charged.
- The budget resets each calendar month, but billing does not come back by itself.

## Deploy, test and recover

```sh
./deploy.sh gamer-nt 10              # rerunnable; DRY_RUN=true ./deploy.sh ... logs instead of acting
gcloud pubsub topics publish billing-budget-alerts --project=gamer-nt \
  --message='{"budgetDisplayName":"test","costAmount":10.5,"budgetAmount":10.0}'   # only with DRY_RUN=true
gcloud logging read 'resource.labels.service_name="billing-kill-switch"' --project=gamer-nt --freshness=1h
gcloud billing projects link gamer-nt --billing-account=01A44D-0A06F9-E3C5EA       # turn billing back on
```

After billing is turned back on in the same month, the next budget message will cut it off again. Raise the budget first, or redeploy with `DRY_RUN=true`.
