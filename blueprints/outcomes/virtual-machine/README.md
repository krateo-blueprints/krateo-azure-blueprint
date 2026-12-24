# Azure virtual machine

A Linux machine (Ubuntu 24.04 LTS) on Azure that you can log in to over SSH, from one short form. You don't need to know
anything about Azure networking.

**Status: alpha, not yet proven on Azure.** The chart renders, and its fields match the custom resource definitions of
Azure Service Operator v2.21.1 and v2.23.0. It has not been created, used and deleted in a real subscription yet.

## What you get

- a virtual machine with a fixed public address and an encrypted disk
- its own resource group and network, so nothing existing is touched
- a firewall that admits SSH only from the address range you name; passwords are switched off

## What you choose

| value | default | what it is |
|---|---|---|
| `sshPublicKey` | none, needed | the public half of your SSH key: ed25519, or RSA of 2048 bits or more |
| `allowedCidr` | none, needed | the public IPv4 range that may connect; the whole internet is refused |
| `region` | `westeurope` | where it runs |
| `size` | `small` | `small` (2 vCPU, 4 GiB), `medium` (2 vCPU, 8 GiB) or `large` (4 vCPU, 16 GiB): `Standard_D2als_v7`, `Standard_D2as_v7`, `Standard_D4as_v7` |
| `diskGiB` | `30` | size of the encrypted disk |

Only `allowedCidr` and `size` can be changed later; a new size restarts the machine. For anything else, create a new one.

## What must exist first

- Azure Service Operator, with a `crdPattern` that covers `resources.azure.com/*;network.azure.com/*;compute.azure.com/*`.
  See [installing the operator](../../../docs/installing-controllers.md).
- An Azure credential, either for the whole operator or as the `aso-credential` Secret in the composition's namespace. It
  must be allowed to create resource groups, networks and machines. See [authentication](../../../docs/authentication.md).
- Enough quota in the subscription, in the region you choose: 2 vCPU of the Dalsv7 family for `small`, 2 or 4 vCPU of the Dasv7
  family for `medium` or `large`. The Azure providers `Microsoft.Compute` and `Microsoft.Network` must be registered.

## Log in

Everything is named after the composition's Helm release, with dots replaced by dashes.

```sh
kubectl get publicipaddresses.network.azure.com <name> -n <namespace> -o jsonpath='{.status.ipAddress}'
ssh azureuser@<address>
```

If the connection times out, check that the address you connect from is inside `allowedCidr`.

## Good to know

- Azure charges for the machine, its disk and its public address for as long as the composition exists. Shutting Linux down
  from inside does not stop the charge for the machine.
- The processors are yours all the time: the machine doesn't slow down when it runs at full speed for long.
- **Deleting the composition deletes the machine, its disk and its whole resource group, with everything in it**, including
  anything you added to that group by hand. There is no backup.
- The resource group is called `krateo-<name>-<code>`. The code comes from the namespace and the name, so two compositions
  in one cluster never share a group. Two clusters that use the same subscription, namespace and name would: use different
  names there.
