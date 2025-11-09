using './main.bicep'

param environmentName = 'cae-monitoring'
param containerAppName = 'ca-monitoring-app'
param location = 'polandcentral'
param cpuCores = '0.25'
param memorySize = '0.5Gi'
param minReplicas = 0
param maxReplicas = 3
param targetPort = 80
param allowedIpAddress = readEnvironmentVariable('ALLOWED_IP_ADDRESS')
param acrLoginServer = readEnvironmentVariable('ACR_URL')
param containerImage = '${readEnvironmentVariable('ACR_URL')}/container-apps-monitoring:${readEnvironmentVariable('ACR_TAG')}'
param acrUsername = readEnvironmentVariable('ACR_USERNAME')
param acrPassword = readEnvironmentVariable('ACR_PASSWORD')

