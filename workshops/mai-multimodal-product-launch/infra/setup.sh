#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

# Deploy the Azure resources for this workshop and write ../.env.
#
#   bash infra/setup.sh                    # defaults: eastus, rg-mai-multimodal-product-launch
#   AZURE_LOCATION=swedencentral AZURE_RESOURCE_GROUP=rg-my-launch bash infra/setup.sh
#
# Creates: a Microsoft Foundry resource + project, MAI-Image-2.7 and MAI-Image-2.7-Flash
# deployments, and the Foundry User role for you. Voice and transcription need no deployment.
#
# Already have a Foundry resource with the image models deployed? Point at it, and nothing is created:
#
#   AZURE_RESOURCE_GROUP=rg-existing FOUNDRY_ACCOUNT_NAME=my-foundry bash infra/setup.sh
#
# Optional: FOUNDRY_PROJECT_NAME (default: the resource's first project), and MODEL_IMAGE_HERO /
# MODEL_IMAGE_BULK if your deployment names differ from the model names.
set -euo pipefail

INFRA_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSHOP_DIR="$(dirname "$INFRA_DIR")"
ENV_FILE="$WORKSHOP_DIR/.env"

# eastus offers every MAI model used here. Other regions may lack voices or image models.
LOCATION="${AZURE_LOCATION:-eastus}"
RESOURCE_GROUP="${AZURE_RESOURCE_GROUP:-rg-mai-multimodal-product-launch}"
IMAGE_MODELS=("MAI-Image-2.7" "MAI-Image-2.7-Flash")

set_env() {
  local key="$1" value="$2"
  touch "$ENV_FILE"
  if grep -q "^${key}=" "$ENV_FILE"; then
    sed -i "s|^${key}=.*|${key}=${value}|" "$ENV_FILE"
  else
    echo "${key}=${value}" >> "$ENV_FILE"
  fi
}

echo "==> Checking Azure sign-in"
if ! az account show >/dev/null 2>&1; then
  echo "⚠️  Not signed in. Run: az login --use-device-code   then run this script again."
  exit 1
fi
SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
echo "    Subscription: $(az account show --query name -o tsv)"

USER_TYPE="$(az account show --query user.type -o tsv)"
if [[ "$USER_TYPE" == "servicePrincipal" ]]; then
  PRINCIPAL_ID="$(az ad sp show --id "$(az account show --query user.name -o tsv)" --query id -o tsv)"
  PRINCIPAL_TYPE="ServicePrincipal"
else
  PRINCIPAL_ID="$(az ad signed-in-user show --query id -o tsv)"
  PRINCIPAL_TYPE="User"
fi

if [[ -n "${FOUNDRY_ACCOUNT_NAME:-}" ]]; then
  ACCOUNT="$FOUNDRY_ACCOUNT_NAME"
  if [[ -z "${AZURE_RESOURCE_GROUP:-}" ]]; then
    echo "⚠️  FOUNDRY_ACCOUNT_NAME is set, so also set AZURE_RESOURCE_GROUP to the group it lives in."
    exit 1
  fi
  echo "==> Using existing Foundry resource $ACCOUNT in $RESOURCE_GROUP (nothing will be created)"
  if ! ACCOUNT_ID="$(az cognitiveservices account show --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" --query id -o tsv 2>/dev/null)"; then
    echo "⚠️  Can't find $ACCOUNT in $RESOURCE_GROUP. Check both names and your subscription."
    exit 1
  fi
  LOCATION="$(az cognitiveservices account show --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" --query location -o tsv)"
  PROJECT="${FOUNDRY_PROJECT_NAME:-$(az rest --method get --uri "https://management.azure.com${ACCOUNT_ID}/projects?api-version=2025-06-01" \
    --query "value[0].name" -o tsv | sed 's|.*/||')}"
  if [[ -z "$PROJECT" ]]; then
    echo "⚠️  $ACCOUNT has no Foundry project. Create one in the Foundry portal, or run this script without FOUNDRY_ACCOUNT_NAME."
    exit 1
  fi

  HERO="${MODEL_IMAGE_HERO:-${IMAGE_MODELS[0]}}"
  BULK="${MODEL_IMAGE_BULK:-${IMAGE_MODELS[1]}}"
  DEPLOYED="$(az cognitiveservices account deployment list --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" --query "[].name" -o tsv)"
  DEPLOY_IMAGES=true
  for deployment in "$HERO" "$BULK"; do
    if ! grep -qx "$deployment" <<<"$DEPLOYED"; then
      DEPLOY_IMAGES=false
      echo "⚠️  No deployment named $deployment. Notebook 01 will only replay until you deploy it, or set MODEL_IMAGE_HERO / MODEL_IMAGE_BULK."
    fi
  done
  [[ "$DEPLOY_IMAGES" == true ]] && echo "    ✅ $HERO, $BULK"

  if ! az role assignment list --assignee "$PRINCIPAL_ID" --scope "$ACCOUNT_ID" --include-inherited \
      --query "[?roleDefinitionName=='Foundry User' || roleDefinitionName=='Foundry Owner' || roleDefinitionName=='Owner'] | [0].id" -o tsv | grep -q .; then
    echo "⚠️  You don't seem to have the Foundry User role on $ACCOUNT. Ask an owner to grant it; live calls will return 403 until then."
  fi

  echo "==> Writing $ENV_FILE"
  [[ -f "$ENV_FILE" ]] || cp "$WORKSHOP_DIR/.env.example" "$ENV_FILE"
  set_env AZURE_LOCATION "$LOCATION"
  set_env AZURE_RESOURCE_GROUP "$RESOURCE_GROUP"
  set_env FOUNDRY_ACCOUNT_NAME "$ACCOUNT"
  set_env FOUNDRY_PROJECT_ENDPOINT "https://${ACCOUNT}.services.ai.azure.com/api/projects/${PROJECT}"
  if [[ "$DEPLOY_IMAGES" == true ]]; then
    set_env MODEL_IMAGE_HERO "$HERO"
    set_env MODEL_IMAGE_BULK "$BULK"
    # For MAI image deployments, capacity is requests per minute. Pace to the slower of the two.
    RPM="$(az cognitiveservices account deployment list --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" \
      --query "min([?name=='$HERO' || name=='$BULK'].sku.capacity)" -o tsv)"
    if [[ -n "$RPM" ]]; then set_env RATE_LIMIT_RPM "$RPM"; fi
  fi
  echo
  echo "✅ Done. .env points at $ACCOUNT ($LOCATION), project $PROJECT. Nothing was created."
  echo "   Don't run infra/teardown.sh on a shared resource group: it deletes the whole group."
  exit 0
fi

echo "==> Checking which MAI image models $LOCATION offers"
AVAILABLE="$(az rest --method get \
  --uri "https://management.azure.com/subscriptions/${SUBSCRIPTION_ID}/providers/Microsoft.CognitiveServices/locations/${LOCATION}/models?api-version=2025-06-01" \
  --query "value[?model.format=='Microsoft'].model.name" -o tsv 2>/dev/null || true)"
DEPLOY_IMAGES=true
for model in "${IMAGE_MODELS[@]}"; do
  if ! grep -qx "$model" <<<"$AVAILABLE"; then
    DEPLOY_IMAGES=false
    echo "⚠️  $model isn't offered in $LOCATION. Skipping image models; notebook 01 will only replay."
    echo "    To run 01 live, use a region that offers it, e.g. AZURE_LOCATION=eastus."
    break
  fi
done
[[ "$DEPLOY_IMAGES" == true ]] && echo "    ✅ ${IMAGE_MODELS[*]}"

echo "==> Creating resource group $RESOURCE_GROUP in $LOCATION"
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" \
  --tags workshop=mai-multimodal-product-launch --output none

echo "==> Deploying the Foundry resource and project (a few minutes)"
OUTPUTS="$(az deployment group create \
  --name mai-multimodal-product-launch \
  --resource-group "$RESOURCE_GROUP" \
  --template-file "$INFRA_DIR/main.bicep" \
  --parameters location="$LOCATION" principalId="$PRINCIPAL_ID" principalType="$PRINCIPAL_TYPE" deployImageModels="$DEPLOY_IMAGES" \
  --query properties.outputs -o json)"

output() { python3 -c "import json,sys; print(json.load(sys.stdin)['$1']['value'])" <<<"$OUTPUTS"; }

echo "==> Writing $ENV_FILE"
[[ -f "$ENV_FILE" ]] || cp "$WORKSHOP_DIR/.env.example" "$ENV_FILE"
set_env AZURE_LOCATION "$LOCATION"
set_env AZURE_RESOURCE_GROUP "$RESOURCE_GROUP"
set_env FOUNDRY_ACCOUNT_NAME "$(output accountName)"
set_env FOUNDRY_PROJECT_ENDPOINT "$(output projectEndpoint)"
if [[ "$DEPLOY_IMAGES" == true ]]; then
  set_env MODEL_IMAGE_HERO "${IMAGE_MODELS[0]}"
  set_env MODEL_IMAGE_BULK "${IMAGE_MODELS[1]}"
  set_env RATE_LIMIT_RPM 5
fi

echo
echo "✅ Done. Resources are in $RESOURCE_GROUP ($LOCATION)."
echo "   New role assignments can take a few minutes to apply. If the first live call returns 401 or 403, wait and retry."
echo "   Switch a notebook to live with DEMO_MODE=\"live\" in its mode cell, or DEMO_MODE=live in .env."
echo "   When you're finished: bash infra/teardown.sh"
