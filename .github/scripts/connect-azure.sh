#!/usr/bin/env bash
# Run once in Azure Portal's Bash Cloud Shell, with the showroom subscription selected.
set -euo pipefail

group=rg-audi-showroom
app=audi-showroom
identity=id-audi-showroom-github
issuer=https://token.actions.githubusercontent.com
subject=repo:Alex-Cristian/Django-project:ref:refs/heads/main
audience=api://AzureADTokenExchange

scope=$(az webapp show -g "$group" -n "$app" --query id -o tsv)
if [[ -z $(az identity list -g "$group" --query "[?name=='$identity'].id | [0]" -o tsv) ]]; then
    az identity create -g "$group" -n "$identity" -l francecentral -o none
fi

credential=(--resource-group "$group" --identity-name "$identity")
existing=$(az identity federated-credential list "${credential[@]}" --query "[?name=='github-main'].name | [0]" -o tsv)
if [[ -z "$existing" ]]; then
    az identity federated-credential create "${credential[@]}" --name github-main \
        --issuer "$issuer" --subject "$subject" --audiences "$audience" -o none
else
    matches=$(az identity federated-credential list "${credential[@]}" \
        --query "length([?name=='github-main' && issuer=='$issuer' && subject=='$subject' && contains(audiences, '$audience')])" -o tsv)
    if [[ "$matches" != 1 ]]; then
        echo 'The existing github-main credential has a different trust configuration.' >&2
        exit 1
    fi
fi

principal=$(az identity show -g "$group" -n "$identity" --query principalId -o tsv)
az role assignment create --role 'Website Contributor' --scope "$scope" \
    --assignee-object-id "$principal" --assignee-principal-type ServicePrincipal -o none

az webapp config appsettings set -g "$group" -n "$app" --settings \
    SHOWROOM_DEMO=1 CATALOG_STORAGE_URL=https://staudishowroom.blob.core.windows.net \
    SCM_DO_BUILD_DURING_DEPLOYMENT=true -o none

client=$(az identity show -g "$group" -n "$identity" --query clientId -o tsv)
tenant=$(az account show --query tenantId -o tsv)
subscription=$(az account show --query id -o tsv)
echo "AZURE_CLIENT_ID=$client"
echo "AZURE_TENANT_ID=$tenant"
echo "AZURE_SUBSCRIPTION_ID=$subscription"
