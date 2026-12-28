# Azure virtual machine

A Linux machine (Ubuntu 24.04 LTS) on Azure that you can log in to over SSH, from one short form. You don't need to know
anything about Azure networking.

**Status: alpha.** Created, used, changed and deleted on real Azure once, before its first release; see [Tested](#tested) for what that
covers.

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
- To take the blueprint itself away, and not just one machine, read
  [Remove a blueprint](https://krateo-platformops.github.io/krateo-docs/next/self-service/blueprints/publish-a-blueprint#remove-a-blueprint)
  first: it can delete every machine ordered from it.

## Tested

On 28 December 2026, on real Azure in `westeurope`, through Krateo (core-provider 2.13.187) in a kind cluster, with Azure Service
Operator 2.21.1 installed from `krateo-azure-aso`:

| | |
|---|---|
| Created | SSH login after 162 seconds |
| Used | Ubuntu 24.04 with 2 vCPU, 4 GiB of memory and a 30 GiB disk; it reached github.com, but one try to ubuntu.com got no answer within 15 seconds; only SSH keys are accepted, and Azure's firewall rule names only the chosen address |
| Left running | nothing was replaced or restarted in 5.5 minutes, with a comparison every minute |
| Changed | a new address range reached the firewall after 6 seconds; another SSH key was refused, and the same machine kept running |
| Deleted | gone from Azure after 141 seconds, nothing left behind; also while a change of region was being refused |
| Cost while running | about EUR 70 a month before VAT in the small size (prices of 24 December 2026) |

**Not tested yet:** the medium and large sizes and changing the size, other regions, disks other than 30 GiB, and workload identity.
