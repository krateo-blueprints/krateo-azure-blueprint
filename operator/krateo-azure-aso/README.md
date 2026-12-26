# Azure Service Operator

Installs [Azure Service Operator](https://azure.github.io/azure-service-operator/), which creates and manages Azure resources from Kubernetes. The Azure blueprints need it.

Install it once per cluster. A second installation is refused, also in another namespace. This command finds the first one:

```sh
kubectl get deployments --all-namespaces --selector app.kubernetes.io/name=azure-service-operator
```

## What must exist first
- cert-manager.
- An Azure identity for the operator, in a Secret named `aso-controller-settings` in the namespace of this installation. Its keys are `AZURE_TENANT_ID`,
  `AZURE_SUBSCRIPTION_ID`, `AZURE_CLIENT_ID` and `AZURE_CLIENT_SECRET`. Never enter the client secret in the form: the chart refuses it.

With workload identity you need no Secret of your own: set `useWorkloadIdentityAuth` and `createAzureOperatorSecret` to `true` and enter the three ids.

## Which resources it can manage
Always set `crdPattern`: **left empty, the operator installs no Azure resource type at all** and shows no error. Name the groups you use, separated by semicolons,
or enter `*` for all of them:

```yaml
azure-service-operator:
  crdPattern: "resources.azure.com/*;network.azure.com/*;compute.azure.com/*"
```

The operator installs their definitions itself, so its two pods restart once after the first start.

## What stays after you delete it
- The definitions of the Azure resource types. Deleting them would also delete every object of those types.
- Two certificate Secrets in the namespace of the installation: `metrics-server-cert` and `webhook-server-cert`.

Delete your Azure objects **before** the operator. Without it nothing deletes the resources in Azure, and they keep costing money.
