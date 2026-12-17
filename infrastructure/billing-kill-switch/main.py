"""Cloud Run function that unlinks a project from billing once its budget is spent.

A Cloud Billing budget publishes its current cost to a Pub/Sub topic several times a
day. This function receives each message and, when costAmount reaches budgetAmount,
removes the billing account from the project named in the PROJECT_ID environment
variable. Removing billing stops every paid service in that project.
"""

import base64
import json
import logging
import os

import functions_framework
from google.cloud import billing_v1

# The functions framework configures the root logger first, so basicConfig would be ignored.
logging.getLogger().setLevel(logging.INFO)

PROJECT_ID = os.environ["PROJECT_ID"]
# Set DRY_RUN=true to log the decision without unlinking billing, for testing.
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"

billing_client = billing_v1.CloudBillingClient()


@functions_framework.cloud_event
def stop_billing(cloud_event):
    """Unlinks billing from PROJECT_ID when the budget message reports cost at or over budget.

    cloud_event is the Pub/Sub CloudEvent from Eventarc. Its message data is the budget
    notification JSON, for example {"costAmount": 10.4, "budgetAmount": 10.0, ...}.
    """
    notification = json.loads(base64.b64decode(cloud_event.data["message"]["data"]))
    cost_amount = float(notification["costAmount"])
    budget_amount = float(notification["budgetAmount"])
    logging.info(
        "Budget %s for %s: cost %.2f of %.2f",
        notification.get("budgetDisplayName"),
        PROJECT_ID,
        cost_amount,
        budget_amount,
    )
    if cost_amount < budget_amount:
        return

    project_name = f"projects/{PROJECT_ID}"
    billing_info = billing_client.get_project_billing_info(name=project_name)
    if not billing_info.billing_enabled:
        logging.info("Billing is already disabled for %s", PROJECT_ID)
        return
    if DRY_RUN:
        logging.warning("DRY_RUN: would disable billing for %s", PROJECT_ID)
        return

    billing_client.update_project_billing_info(
        name=project_name,
        project_billing_info=billing_v1.ProjectBillingInfo(billing_account_name=""),
    )
    logging.warning("Disabled billing for %s: cost %.2f >= budget %.2f", PROJECT_ID, cost_amount, budget_amount)
