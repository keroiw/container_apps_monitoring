# Overview

This repository contains a sample FastAPI application that demonstrates how to configure an application hosted on Azure Container Apps to send telemetry data to Application Insights. 

# Infrastructure Setup

Infrastructure is defined in Bicep files (see `bicep` folder). To set up the infrastructure, you need:

1. Azure Subscription
2. Azure CLI
3. Azure Container Registry (ACR)

## Deployment Steps

The following steps describe how to deploy the infrastructure using Bicep files: 
```bash
# Login to Azure CLI
az login

# Login to ACR
az acr login --name <your container registry name>

# Export environment variables
export ACR_URL="<your container registry url>"
export ACR_USERNAME="<your container registry user name>"
export ACR_PASSWORD=$(az acr credential show --name $ACR_USERNAME --query "passwords[0].value" -o tsv)
export ALLOWED_IP_ADDRESS="<your IP Address>"
export ACR_TAG="<your ACR TAG>"
export RESOURCE_GROUP="<your resource group>"

# Build the image from the repository root
cd <project root>
docker build -f app/Dockerfile -t $ACR_URL/container-apps-monitoring:$ACR_TAG .

# Push the image to ACR
docker push $ACR_URL/container-apps-monitoring:$ACR_TAG

# Deploy the infrastructure
az deployment group create \
  --resource-group $RESOURCE_GROUP \
  --template-file ./bicep/main.bicep \
  --parameters ./bicep/main.bicepparam
```

## Updating the Application

You can deploy new versions using the following approach:

```bash
export ACR_TAG="<new ACR TAG>"
az containerapp update \
  --name ca-monitoring-app \
  --resource-group $RESOURCE_GROUP \
  --image $ACR_URL/container-apps-monitoring:$ACR_TAG
```
