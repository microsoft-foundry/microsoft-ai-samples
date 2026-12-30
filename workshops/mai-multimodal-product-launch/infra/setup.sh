#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

# Set up the Azure resources for this workshop and write ../.env.
#
#   bash infra/setup.sh          # reuse a Foundry resource, or create one after you confirm
#   bash infra/setup.sh --yes    # no questions: reuse what .env names, otherwise create
#
# Reuse comes first. If this folder's .env (or your shell) sets FOUNDRY_ACCOUNT_NAME and
# AZURE_RESOURCE_GROUP, that resource is used and nothing is created. Otherwise the script lists
# the Foundry resources in your subscription so you can pick one, and asks before it creates:
# a resource group (default rg-mai-multimodal-product-launch in eastus, or AZURE_RESOURCE_GROUP and
# AZURE_LOCATION), a Microsoft Foundry resource + project, MAI-Image-2.7 and MAI-Image-2.7-Flash
# deployments, and the Foundry User role for you. Voice and transcription need no deployment.
#
# Optional: FOUNDRY_PROJECT_NAME (default: the resource's first project), and MODEL_IMAGE_HERO /
# MODEL_IMAGE_BULK if your deployment names differ from the model names.
set -euo pipefail

INFRA_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSHOP_DIR="$(dirname "$INFRA_DIR")"
ENV_FILE="$WORKSHOP_DIR/.env"
ASSUME_YES=false
[[ "${1:-}" == "--yes" || "${1:-}" == "-y" ]] && ASSUME_YES=true

read_env() { [[ -f "$ENV_FILE" ]] && grep -E "^$1=" "$ENV_FILE" | tail -1 | cut -d= -f2- || true; }

# Settings in your shell win; otherwise reuse what .env already says.
AZURE_RESOURCE_GROUP="${AZURE_RESOURCE_GROUP:-$(read_env AZURE_RESOURCE_GROUP)}"
AZURE_LOCATION="${AZURE_LOCATION:-$(read_env AZURE_LOCATION)}"
FOUNDRY_ACCOUNT_NAME="${FOUNDRY_ACCOUNT_NAME:-$(read_env FOUNDRY_ACCOUNT_NAME)}"
MODEL_IMAGE_HERO="${MODEL_IMAGE_HERO:-$(read_env MODEL_IMAGE_HERO)}"
MODEL_IMAGE_BULK="${MODEL_IMAGE_BULK:-$(read_env MODEL_IMAGE_BULK)}"

# eastus offers every MAI model used here. Other regions may lack voices or image models.
LOCATION="${AZURE_LOCATION:-eastus}"
RESOURCE_GROUP="${AZURE_RESOURCE_GROUP:-rg-mai-multimodal-product-launch}"
IMAGE_MODELS=("MAI-Image-2.7" "MAI-Image-2.7-Flash")
STREAMING_MODEL="MAI-Transcribe-2-Streaming"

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

if [[ -z "$FOUNDRY_ACCOUNT_NAME" && -t 0 && "$ASSUME_YES" == false ]]; then
  mapfile -t FOUND < <(az cognitiveservices account list --query "[?kind=='AIServices'].[name, resourceGroup, location]" -o tsv)
  if (( ${#FOUND[@]} )); then
    echo "==> Foundry resources already in this subscription"
    for i in "${!FOUND[@]}"; do
      read -r name group region <<<"${FOUND[$i]}"
      printf "    %2d) %s  (%s, %s)\n" "$((i + 1))" "$name" "$group" "$region"
    done
    read -r -p "    Reuse one? Enter its number, or press Enter to create a new one: " PICK
    if [[ "$PICK" =~ ^[0-9]+$ ]] && (( PICK >= 1 && PICK <= ${#FOUND[@]} )); then
      read -r FOUNDRY_ACCOUNT_NAME AZURE_RESOURCE_GROUP _ <<<"${FOUND[$((PICK - 1))]}"
      RESOURCE_GROUP="$AZURE_RESOURCE_GROUP"
    fi
  fi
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
    echo "    Deleted it with teardown.sh? Remove FOUNDRY_ACCOUNT_NAME from .env, then run this script again to create a new one."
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
  STREAMING="$(az cognitiveservices account deployment list --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" \
    --query "[?properties.model.name=='$STREAMING_MODEL'].name | [0]" -o tsv)"
  if [[ -n "$STREAMING" ]]; then
    set_env MODEL_TRANSCRIBE_STREAMING "$STREAMING"
    echo "    ✅ Live captions (03, section 3.10) will use $STREAMING"
  else
    set_env MODEL_TRANSCRIBE_STREAMING ""  # Clear a name left over from another resource
    echo "    ℹ️  No $STREAMING_MODEL deployment, so section 3.10 (live captions) will skip."
  fi
  VIDEO="$(az cognitiveservices account deployment list --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" \
    --query "[?properties.model.name=='Fal-LTX-2.5-Fast'].name | [0]" -o tsv)"
  if [[ -n "$VIDEO" ]]; then
    set_env MODEL_VIDEO "$VIDEO"
    echo "    ✅ The launch film (05) will use $VIDEO"
  else
    set_env MODEL_VIDEO ""
    echo "    ℹ️  No Fal-LTX-2.5-Fast deployment, so 05 (the launch film) can only replay. Deploy it in the Foundry portal to run it live."
  fi
  DECISION="$(az cognitiveservices account deployment list --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" \
    --query "[?properties.model.name=='Microsoft-Decision-1.1'].name | [0]" -o tsv)"
  if [[ -n "$DECISION" ]]; then
    set_env MODEL_DECISION "$DECISION"
    echo "    ✅ The launch check (06) will use $DECISION"
  else
    set_env MODEL_DECISION ""
    echo "    ℹ️  No Microsoft-Decision-1.1 deployment, so 06 (ready for launch?) can only replay. Deploy it in the Foundry portal to run it live."
  fi
  CHAT="$(az cognitiveservices account deployment list --name "$ACCOUNT" --resource-group "$RESOURCE_GROUP" \
    --query "[?name=='${MODEL_CHAT:-gpt-6.2-sol}'].name | [0]" -o tsv)"
  if [[ -n "$CHAT" ]]; then
    set_env MODEL_CHAT "$CHAT"
    echo "    ✅ The latency comparison in 06 will use $CHAT"
  else
    set_env MODEL_CHAT ""  # Empty tells 06 to skip the comparison
    echo "    ℹ️  No ${MODEL_CHAT:-gpt-6.2-sol} deployment, so 06 skips its latency comparison. Set MODEL_CHAT to another chat deployment to add it."
  fi
  echo
  echo "✅ Done. .env points at $ACCOUNT ($LOCATION), project $PROJECT. Nothing was created."
  echo "   Don't run infra/teardown.sh on a shared resource group: it deletes the whole group."
  exit 0
fi

echo "==> No existing Foundry resource chosen, so this creates new ones:"
echo "    resource group $RESOURCE_GROUP in $LOCATION, a Foundry resource and project, and the image model deployments."
if [[ "$ASSUME_YES" == false ]]; then
  if [[ ! -t 0 ]]; then
    echo "⚠️  Not running interactively, so nothing was created. Run again with --yes to create them."
    exit 1
  fi
  read -r -p "    Create them? [y/N] " CONFIRM
  if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
    echo "Nothing was created."
    exit 0
  fi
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
DEPLOY_STREAMING=false
if grep -qx "$STREAMING_MODEL" <<<"$AVAILABLE"; then
  DEPLOY_STREAMING=true
  echo "    ✅ $STREAMING_MODEL, for live captions in 03"
else
  echo "    ℹ️  $STREAMING_MODEL isn't offered in $LOCATION, so section 3.10 (live captions) will skip."
fi

echo "==> Creating resource group $RESOURCE_GROUP in $LOCATION"
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" \
  --tags workshop=mai-multimodal-product-launch --output none

echo "==> Deploying the Foundry resource and project (a few minutes)"
OUTPUTS="$(az deployment group create \
  --name mai-multimodal-product-launch \
  --resource-group "$RESOURCE_GROUP" \
  --template-file "$INFRA_DIR/main.bicep" \
  --parameters location="$LOCATION" principalId="$PRINCIPAL_ID" principalType="$PRINCIPAL_TYPE" deployImageModels="$DEPLOY_IMAGES" deployStreaming="$DEPLOY_STREAMING" \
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
[[ "$DEPLOY_STREAMING" == true ]] && set_env MODEL_TRANSCRIBE_STREAMING "$STREAMING_MODEL"

echo
echo "✅ Done. Resources are in $RESOURCE_GROUP ($LOCATION)."
echo "   New role assignments can take a few minutes to apply. If the first live call returns 401 or 403, wait and retry."
echo "   For 05 (the launch film), deploy Fal-LTX-2.5-Fast in the Foundry portal, then run this script again to add it to .env."
echo "   For 06 (ready for launch?), deploy Microsoft-Decision-1.1 (name it, for example, Decision-1.1) the same way."
echo "   Switch a notebook to live with DEMO_MODE=\"live\" in its mode cell, or DEMO_MODE=live in .env."
echo "   When you're finished: bash infra/teardown.sh"
