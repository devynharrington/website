+++
title = "How I Recovered My NVMe Datastore, Rebuilt vCenter and Licensed ESX 9.1.2 with VCF Operations"
date = "2026-12-29"
draft = false
slug = "ms-a2-esx-nvme-recovery-vcf-licensing"
author = "Devyn Harrington"
description = "How I recovered a 4 TB NVMe datastore, reinstalled ESX 9.1.2, deployed vCenter and the VCF License Server from my Mac and licensed all 16 cores with VCF Operations."
images = ["/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/00-featured-vcf-operations-get-started.png"]
showHero = false
keywords = ["ESX 9.1.2 license expired", "Samsung 990 PRO Dead or Error", "MINISFORUM MS-A2", "NVMe Memory Tiering", "VCF 9.1 licensing", "VCF Download Tool macOS", "VMUG Advantage", "VCP-VCF Refresher 2"]
tags = ["Home Lab", "VMware Cloud Foundation", "VCF Operations", "ESX", "vCenter", "NVMe Memory Tiering", "MINISFORUM MS-A2", "Samsung 990 PRO", "Licensing", "VMUG Advantage"]
categories = ["Home Lab"]
showDate = true
showReadingTime = true
showWordCount = false
showTableOfContents = true
technicalWalkthrough = true
enableCodeCopy = true
+++

<link rel="stylesheet" href="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/screenshots.css">

On December 28, I logged into [my home lab](/homelab/building-a-single-node-nested-vmware-cloud-foundation-9-1-home-lab/) with plans to upgrade ESX and vCenter Server to **9.1.2** in preparation for an air-gapped nested VMware Cloud Foundation (VCF) deployment.

This is what greeted me.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/01-license-expired.webp" alt="ESX Host Client warning. Your license for ESX has expired." width="310px" height="auto" variant="technical" >}}

That one’s on me. I’d been so focused on spinning up nested VCF environments on my [MINISFORUM MS-A2](https://williamlam.com/2025/06/vmware-cloud-foundation-vcf-on-minisforum-ms-a2.html) that I hadn’t thought through how to license the one host that wasn’t nested.

I had a valid personal-use entitlement for **128 cores**. I only needed 16.

In the days of perpetual licensing, I could’ve entered a license key and moved on. With [VCF 9.1](https://blogs.vmware.com/cloud-foundation/2026/05/18/vcf-9-1-licensing-programmatic-centralized-and-built-to-scale/), licensing is managed through VCF Operations and the [VCF Business Services console](https://vcf.broadcom.com/).

There was just one problem. When I tore down my last nested environment, my only instance of VCF Operations went with it.

I now needed to deploy VCF Operations and a License Server on the very host that would no longer let me power on a VM.

Since I was already planning to upgrade, I decided a clean installation of ESX made sense for my lab. This time, I’d keep the management and licensing infrastructure separate from anything I planned to tear down and rebuild.

Before shutting down the MS-A2, I opened the console of my existing vCenter Server Appliance.

That’s when I realized I had more than a licensing issue.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/02-vcenter-read-only.webp" alt="vCenter console reporting an aborted EXT4 journal and read-only remounts on dm-10 and dm-13" caption="The appliance had aborted its EXT4 journal and was remounting filesystems read-only." width="880px" height="auto" variant="technical" >}}

## Tracing the errors from vCenter to the 4 TB Samsung {#storage}

`vc01`, the vCenter VM that manages the MS-A2, was still running but had lost write access to two filesystems. [Broadcom KB 456188](https://knowledge.broadcom.com/external/article/456188/vcenter-server-appliance-inaccessible-wi.html) describes similar errors when the appliance loses access to storage. Before trying to repair anything inside the VM, I checked whether ESX could still see its disks.

When I [built the lab in August](/homelab/building-my-vcf-9-1-homelab-bare-metal-esxi-vcenter-vis/#designing-the-nvme-layout), I put `vc01` and William Lam’s [VCF Infrastructure Services Appliance](https://lamw.github.io/vcf-infrastructure-service-appliance/) (`VIS01`) on `nested-vcf`. That’s the datastore on my 4 TB Samsung 990 PRO.

In the Host Client, **Storage → Datastores** showed **0 B** for `nested-vcf`.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/03-inaccessible-vmfs.webp" alt="Host Client listing datastore1 with 1.69 TB free and nested-vcf inaccessible at zero bytes" caption="The other datastore, datastore1 on the 2 TB boot drive, still had 1.69 TB free." width="900px" height="auto" variant="technical" >}}

I switched to **Storage → Devices** to check the drive itself.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/04-dead-or-error.webp" alt="The 1 TB and 2 TB Samsung drives are attached while the 4 TB 990 PRO reports Dead or Error" caption="The 1 TB and 2 TB drives were attached. The 4 TB 990 PRO showed Dead or Error." width="900px" height="auto" variant="technical" >}}

ESX reported **Dead or Error** for the drive I’d planned to use for the entire nested lab.

### Following the errors back to the controller

I connected to the MS-A2 over SSH and [listed the NVMe controllers and devices](https://developer.broadcom.com/xapis/esxcli-command-reference/latest/namespace/esxcli_nvme.html) so I could match the 4 TB drive to the errors in `vmkernel.log`.

```sh
esxcli nvme controller list
esxcli nvme device list
grep -iE 'nvme|APD|lost access|I/O error' /var/run/log/vmkernel.log | tail -60
```

Controllers 256 and 257 were online. Controller 258 (`vmhba1`) for the 4 TB Samsung was offline.

```text
Ctlr 258, wait for ready timeout
Controller 258 failed to recover after 73571 attempts, switch to periodical recovery.
Restart controller 258 recovery after 60000 milliseconds.
```

After **73,571 attempts**, ESX still couldn’t reach that controller. I didn’t know yet whether the drive itself had failed.

### What brought the 4 TB drive back {#cold-boot}

A cold start would take `vc01` offline, and the expired evaluation would keep it there. I could rebuild both appliances. If I’d needed to preserve either one, I’d have stopped to verify my off-host backups first.

I shut down the MS-A2 and unplugged it. When I powered it back on, all three Samsungs showed **Attached**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/05-attached.webp" alt="All three 990 PROs attached after the cold start with the 3.64 TB device selected" caption="11:52 a.m. All three drives were attached again. I hadn’t updated the firmware yet." width="900px" height="auto" variant="technical" >}}

At 11:53, I tried to power on `vc01`. The drive was back, but ESX blocked the request because the evaluation had expired.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/06-power-on-failed.webp" alt="ESX refused to power on vc01 because the evaluation period was over and a license was required." width="700px" height="auto" variant="technical" >}}

With vCenter offline, I used the ESX shell to check whether the host had mounted the original Virtual Machine File System (VMFS) datastore.

```sh
esxcli storage core device list
esxcli storage vmfs extent list
esxcli storage filesystem list
vim-cmd vmsvc/getallvms
```

The [VMFS extent list](https://developer.broadcom.com/xapis/esxcli-command-reference/latest/namespace/esxcli_storage.html) mapped `nested-vcf` to partition 1 of the 4 TB drive. `filesystem list` confirmed the volume was mounted, and `getallvms` listed the registered VMs.

**The datastore was back.** Both sets of VM files were there. I still couldn’t tell whether vCenter’s filesystems were healthy.

## Reinstalling ESX and preserving VMFS {#esx}

I could finally move from ESX 9.1.0.0200 to **9.1.2.0100, build 26015476**.

I wanted to keep both datastores intact so I could review the old VM files before deciding what to delete.

All three drives were Samsung 990 PROs. Before booting from USB, I saved their device IDs, the network configuration and the memory tier settings on my Mac mini.

| Drive | What was on it before the reinstall |
| --- | --- |
| 2 TB | ESX, its system volume (OSData) and `datastore1` |
| 4 TB | `nested-vcf`, including the virtual disks for `vc01` and `VIS01` |
| 1 TB | Reserved for NVMe Memory Tiering. No VMFS datastore |

I also ran these commands in the ESX shell and copied the host configuration bundle to the Mac.

```sh
vim-cmd hostsvc/firmware/sync_config
vim-cmd hostsvc/firmware/backup_config
```

In the installer, I matched the device ID to the **2 TB boot drive**. ESX shared that drive with `datastore1`, so I chose **preserve VMFS** to keep that datastore intact. The recovered 4 TB drive holding `nested-vcf` was separate and stayed out of the install.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/07a-disk-selection.webp" alt="ESX disk selection showing 2 TB, 4 TB and 1 TB 990 PRO drives and the SanDisk Cruzer Blade" caption="I selected the 1.82 TiB device. Both larger drives had VMFS partitions." width="870px" height="auto" variant="technical" >}}

{{< alert icon="triangle-exclamation" >}}
**Before pressing F11**, check the full device ID and confirm that **preserve VMFS** is selected. The installer repartitions the selected disk, and choosing overwrite can destroy every VM on it. Verify your off-host backups of any VMs you need. The host configuration bundle doesn’t contain virtual disks or a vCenter backup.
{{< /alert >}}

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/07-confirm-repartition.webp" alt="ESXi 9.1.2 confirmation screen warning that the selected Samsung 990 PRO 2 TB will be repartitioned" caption="I checked the 2 TB model and device ID again on the confirmation screen." width="880px" height="auto" variant="technical" >}}

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/08-install-complete.webp" alt="ESXi 9.1.2 installer confirming a successful installation and a 90-day evaluation" caption="The new installation gave me 90 days. I could power on VMs again and get the host licensed." width="800px" height="auto" variant="technical" >}}

After the reboot, I restored management networking, DNS and time sync (NTP). I rebuilt `vSwitch0` with `vmnic0` as the uplink. Management and `VM Network` were untagged. I reserved `VCF-Trunk` on VLAN 4095 for the nested lab.

I ran `esxcli storage filesystem list` again and compared it with the copy on my Mac. OSData had a new UUID. **Both VMFS datastores had their original UUIDs and exactly the same number of free bytes.**

## Restoring NVMe Memory Tiering {#tiering}

That accounted for two of the three Samsungs. I’d dedicated the 1 TB drive to memory tiering so ESX could move less frequently used memory pages to NVMe and leave more of my [128 GB of DDR5](/homelab/getting-128gb-ddr5-working-on-the-minisforum-ms-a2-9955hx/) available for active workloads.

I’d [configured the tier at 400%](/homelab/building-my-vcf-9-1-homelab-bare-metal-esxi-vcenter-vis/) in August. My inventory showed it was already disabled **before** the reinstall. I don’t know when that changed.

I checked the dedicated 1 TB Samsung with the [ESX 9.1 memory tiering commands](https://blogs.vmware.com/cloud-foundation/2026/09/25/one-namespace-to-rule-them-all-the-new-esxcli-memtier-namespace/).

```sh
esxcli memtier status get
esxcli memtier config get -r
esxcli memtier device list --available
esxcli memtier device list --configured
esxcli storage vmfs extent list
```

I matched the 1 TB drive in `--available` to my inventory, confirmed it wasn’t the boot device and had no partitions or VMFS extents, then put the host in maintenance mode.

**Use only a dedicated, empty drive.** Set `NVME` to the device name from the first column of the available list. I’ve commented out the device selection and the command that enables tiering.

```sh
# NVME='<verified device name from the available list>'
# esxcli memtier enable -d "${NVME:?Verify the dedicated tier device first}" -r 400
esxcli memtier status get
```

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/10-memory-tier.webp" alt="Memory tier enabled on the 1 TB Samsung at 502.67 GiB and 400 percent of DRAM" caption="The ratio is based on physical memory. My 125.7 GiB of usable DRAM gave me a 502.67 GiB NVMe tier." width="680px" height="auto" variant="technical" >}}

I took the host out of maintenance mode with about **628 GiB across both tiers**. The SSD is slower than DRAM, but if you remember [what I paid for the 128 GB kit](/homelab/building-a-single-node-nested-vmware-cloud-foundation-9-1-home-lab/#the-plan-one-physical-host-several-nested-hosts), you know why I’m willing to make that tradeoff.

[William Lam explains why nested ESX VMs don’t use the tier by default](https://williamlam.com/2026/05/vcf-9-1-comprehensive-esx-configuration-workarounds-for-lab-deployments.html). I’ll set `sched.mem.enableNestedTiering` to `true` on each nested host VM before powering it on, then test it under load.

## Samsung firmware and Secure Boot {#firmware}

The cold start had already brought the 4 TB Samsung back. I wanted to compare its firmware with the other two drives before using it again.

```sh
esxcli storage core device list | grep -E 'Display Name:|Model:|Revision:'
```

Only the 4 TB drive was on older firmware. [Samsung’s release notes](https://semiconductor.samsung.com/consumer-storage/support/tools/) mention a fix for intermittent non-recognition in `7B2QJXD7` and improved read stability in `8B2QJXD7`. That gave me a reason to update the drive. I still can’t say why the controller stopped responding.

I downloaded Samsung’s 990 PRO firmware ISO and used [Rufus](https://rufus.ie/en/) on my **Windows laptop** to write it to a USB drive. Check the selected device first. Rufus erases it.

The MS-A2 stopped at `bad shim signature`. I temporarily disabled Secure Boot in the MS-A2 firmware settings and booted the same USB again. I’d only do this with trusted media and physical access to the machine.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/12-featured-samsung-scan.jpg" alt="Samsung SSD Firmware Update Utility 3.1 shows three 990 PROs and the older revision on drive 3" caption="I checked the capacity and serial number. Samsung listed my 4 TB drive third." width="920px" height="auto" variant="technical" >}}

I updated drive 3, booted back into ESX and ran the revision check again.

| Samsung 990 PRO | Before | After |
| --- | --- | --- |
| 1 TB memory tier | `8B2QJXD7` | `8B2QJXD7` |
| 2 TB ESX and management | `8B2QJXD7` | `8B2QJXD7` |
| 4 TB nested lab | **`4B2QJXD7`** | **`8B2QJXD7`** |

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/14-matching-firmware.webp" alt="ESX lists firmware 8B2QJXD7 for the 4 TB, 1 TB and 2 TB Samsung 990 PRO drives" caption="ESX listed that same drive first. All three now matched." width="270px" height="auto" variant="technical" >}}

With both datastores mounted and the memory tier active, I ran two [Secure Boot checks](https://blogs.vmware.com/cloud-foundation/2018/06/06/prepping-an-esxi-6-7-host-for-secure-boot/) from the ESX shell.

```sh
/usr/lib/vmware/secureboot/bin/secureBoot.py -s
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
```

`-s` showed the current state, **Disabled**. The `-c` check verified the installed software signatures, boot modules and acceptance levels. It confirmed I could turn Secure Boot back on.

I enabled Secure Boot in the MS-A2 firmware settings, rebooted and ran the first command again. This time it returned **Enabled**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/16-boot-enabled.webp" alt="secureBoot.py -s returns Enabled with the 502.67 GiB memory tier still active" caption="Secure Boot was enabled. The “Disabled” at the bottom refers to maintenance mode." width="650px" height="auto" variant="technical" >}}

## Why I moved management off the 4 TB drive {#vcenter}

With Secure Boot back on, I opened `nested-vcf` in the Host Client’s datastore browser.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/17-nested-vcf-files.webp" alt="Datastore browser showing the original vc01 and VIS01 folders on nested-vcf" caption="The vc01 and VIS01 folders survived the ESX reinstall and the firmware update." width="850px" height="auto" variant="technical" >}}

I wanted vCenter to stay online whenever I tore down the nested lab. The 2 TB drive had 1.69 TB free on `datastore1`, plenty of room for a fresh vCenter, VCF Operations and the License Server.

I no longer needed the old `vc01` because I was deploying vCenter from scratch. My [MikroTik router](https://manual.mikrotik.com/docs/network-management/dns/) already handled DNS, so I could retire `VIS01` too.

I deleted only the `vc01` and `VIS01` folders, including their virtual disks. That cleanup was optional and permanent. **I kept both datastores**, with `nested-vcf` now free for the new lab.

## Deploying vCenter with the macOS CLI {#vcenter-cli}

I reused the name `vc01` for the new vCenter Server Appliance (VCSA).

On my Mac mini, I mounted the VCSA **9.1.2.0100, build 26005978** ISO and opened the [deployment templates](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/cli-deployment-of-the-vcsa-and-psc-appliance/prepare-json-configuration-files-for-cli-deployment/deployment-templates.html). `embedded_vCSA_on_VC.json` requires a running vCenter. I used `embedded_vCSA_on_ESXi.json` to deploy directly to the MS-A2.

I used a Bash script to deploy vCenter. It uses Python 3 to fill in the template, checks DNS and runs `vcsa-deploy` from the ISO. The downloadable version adds example addresses, an offline preview and a second precheck. It was tested with the 9.1.2 template and a simulated installer.

{{< lab-script src="Deploy-vCenter.sh" >}}

**1. Preview the JSON.** With Python 3 installed, mount the 9.1.2 ISO in Finder and save the script in Downloads. If your mount point differs from `/Volumes/VMware VCSA`, update `iso` in the script first.

```bash
cd "$HOME/Downloads"
bash Deploy-vCenter.sh preview
```

The preview reads the template under `vcsa-cli-installer/templates/install` and prints the path to `vcsa.json` without connecting to ESX.

**2. Edit the settings at the top of `Deploy-vCenter.sh`.** Each run generates fresh JSON under `new_vcsa`. Edits to the preview won’t carry over.

| Section | What I put there |
| --- | --- |
| `esxi` | The existing host’s management IP, `datastore1` and the `VM Network` port group |
| `appliance` | `vc01` as the VM name, Tiny sizing and thin provisioning |
| `network` | The new vCenter’s fully qualified name, static IPv4 address, prefix, gateway and DNS server |
| `os` and `sso` | My NTP server, SSH disabled and `vsphere.local` as the Single Sign-On domain |

Replace the sample names and addresses. In the example, `192.0.2.10` is the **host** and `192.0.2.20` is the **new appliance**. Match the datastore and port group names in the Host Client.

**3. Check DNS and run the [installer precheck](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/cli-deployment-of-the-vcsa-and-psc-appliance/deploy-the-vcsa-by-using-the-cli.html).** I created forward and reverse DNS records for ESX and vCenter first. Each name had to resolve to its assigned IP, and each IP had to resolve back to that name.

```bash
bash Deploy-vCenter.sh precheck
```

`dig` checks both directions. A mismatch stops the script. This build requires `--accept-eula` even with `--precheck-only`. Review the agreement and type `ACCEPT` if you agree.

The three blank password fields trigger prompts for ESX root, appliance root and the SSO administrator. Keep the JSON and logs private.

**4. Deploy the appliance.** Once you see `Precheck passed`, confirm the VM name and IP are available. I checked `esxi.datastore` one last time. After spending the morning recovering `nested-vcf`, I wasn’t about to put vCenter right back on it.

```bash
bash Deploy-vCenter.sh deploy
```

The script repeats the precheck. Type `DEPLOY` to create the VM. `--pause-on-warnings` lets you review installer warnings.

The installer reported **8 minutes and 39 seconds** for the appliance deployment. I signed in to the vSphere Client and found an empty inventory.

I’d deployed vCenter **to the MS-A2**. I still needed to add the MS-A2 **to vCenter**.

### Adding the host to vCenter {#inventory}

I ran `vc01-inventory.py`, a Python script that uses VMware’s [pyVmomi](https://github.com/vmware/pyvmomi) SDK. It created the `DC-Physical` datacenter and `CL-Physical` cluster, then added the MS-A2. With only one host, I left high availability (HA) and Distributed Resource Scheduler (DRS) off.

I wanted to see at a glance which VMs to keep when I tore down a nested lab. The script created four folders under **VMs and Templates → DC-Physical**.

| VM folder | What it’s for |
| --- | --- |
| `01-Management` | VCF Operations and the License Server for the physical host |
| `02-Connected-Staging` | VMs with internet access to download software |
| `03-AirGap-Infrastructure` | DNS, NTP and the offline software depot inside the isolated lab |
| `04-Nested-VCF` | The nested ESX VMs I’ll rebuild between tests |

Only `01-Management` is needed for the next two deployments. The other folders are for the air-gapped lab. We’ll handle network isolation separately.

<details>
<summary>Download the Python example and add the host to vCenter</summary>

This is a new example based on the workflow I used in my lab. It uses placeholder names, prompts for passwords and was tested with [pyVmomi 9.1.2.0](https://pypi.org/project/pyvmomi/9.1.2.0/) against a simulated inventory.

{{< lab-script src="vc01-inventory-example.py" lang="python" >}}

**1. Prepare the Mac.** Save the script in Downloads. I used [PowerShell on macOS](https://learn.microsoft.com/en-us/powershell/scripting/install/install-powershell-on-macos) and [Homebrew Python 3.13](https://formulae.brew.sh/formula/python@3.13). Run these commands in the same PowerShell session.

```powershell
brew install python@3.13
$python313 = "$(brew --prefix python@3.13)/bin/python3.13"
& $python313 -m venv "$HOME/vcf-automation-313"
$python = "$HOME/vcf-automation-313/bin/python"
& $python -m pip install pyvmomi==9.1.2.0
$script = "$HOME/Downloads/vc01-inventory-example.py"
```

**2. Set the targets.** Start with a fresh vCenter and a standalone host. Edit `VCENTER` and `ESX` at the top of the file. Use fully qualified DNS names. Your Mac needs to reach both systems on port 443, and vCenter needs to resolve the host name. Set `SSO_USER` to a vCenter account that can create inventory objects and add hosts. Keep the example inventory names to follow along.

**3. Verify both certificates.** I downloaded the [trusted root CA certificates](https://knowledge.broadcom.com/external/article/414993/data-services-manager-dsm-fails-to-provi.html) directly from vCenter. Replace `<vCenter-FQDN>` with your vCenter Server’s fully qualified domain name and open this URL in your browser.

```text
https://<vCenter-FQDN>/certs/download.zip
```

You can also select **Download trusted root CA certificates** on the vCenter landing page to get the same ZIP.

I used the default VMware Certificate Authority (VMCA). After extracting the ZIP on my Mac, I found the VMCA root certificate in `certs/mac`. For the Python example, save a copy as `~/Downloads/vmca.cer`. The script accepts PEM or DER.

Run each command on the system shown, using a trusted console. In the Python file, paste the text after each `=` between the quotes for the corresponding setting, including the colons.

```bash
# vCenter appliance Bash shell → VMCA_SHA256
openssl x509 -in /var/lib/vmware/vmca/root.cer -noout -fingerprint -sha256
```

```bash
# ESX Shell → ESX_SHA256
openssl x509 -in /etc/vmware/ssl/rui.crt -noout -fingerprint -sha256
```

The example verifies the downloaded root and uses it to check vCenter’s certificate and hostname. It also compares the ESX certificate with the fingerprint from the host. If either check fails, confirm the names and certificates before continuing.

**4. Preview the changes.** Back in PowerShell, enter your vCenter Single Sign-On password when prompted.

```powershell
& $python $script
```

On an empty vCenter, expect one datacenter, one cluster, four VM folders and one host to add. The preview reads the live inventory without changing it. It doesn’t test the ESX root password or guarantee vCenter will accept the changes.

**5. Add the host.** Once the plan matches your lab, run the command again with `--apply`. Enter your SSO password and, when prompted, the ESX root password.

```powershell
& $python $script --apply
```

On this build, [creating the cluster](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.Folder.html#createClusterEx) worked with an empty [`vim.cluster.ConfigSpecEx()`](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.cluster.ConfigSpecEx.html). The example checks that HA, DRS and vSAN are off, creates the missing folders and waits for [`AddHost_Task`](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.ClusterComputeResource.html#addHost) to finish.

If a step fails, earlier changes can remain. Check **Recent Tasks** and run the preview again. The example reuses matching objects and stops if it finds an unexpected datacenter, cluster or host.

</details>

**Prefer the vSphere Client?** In **Hosts and Clusters**, create the datacenter and cluster with HA, DRS and vSAN off. Add the host to the cluster by DNS name, enter its credentials and verify its [certificate fingerprint](https://knowledge.broadcom.com/external/article/377864). Create the four folders under **VMs and Templates → DC-Physical**.

If the cluster wizard doesn’t offer your ESX image, [my August walkthrough](/homelab/building-my-vcf-9-1-homelab-bare-metal-esxi-vcenter-vis/#building-the-initial-vsphere-inventory) shows how to add the host to the datacenter first and extract its image.

Once the MS-A2 showed **Connected** under `CL-Physical`, I noted the cluster path (`DC-Physical/host/CL-Physical`) and VM folder (`01-Management`) for OVF Tool. If you chose different names, update `$target` and `--vmFolder` in the [License Server example](#license-cli).

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/20-inventory-connected.webp" alt="MS-A2 shown as connected above Discovered virtual machine and the four numbered VM folders" caption="The script created the four numbered folders. “Discovered virtual machine” appeared automatically." width="385px" height="auto" variant="technical" >}}

## Splitting my 128-core VCF license {#split}

I wanted the MS-A2 to stay licensed between builds. I decided to split my entitlement and run a separate VCF Operations instance with its own License Server outside the nested lab.

My VCP-VCF certification and [VMUG Advantage](https://vmug.com/advantage) gave me 128 cores. The Ryzen 9 9955HX has 16 physical cores and 32 threads. I reserved **16 cores for the MS-A2** and left **112 for the nested lab**.

In the [VCF Business Services console](https://vcf.broadcom.com/), I confirmed my [previous nested registration](/homelab/vcf-9-1-1-single-node-homelab/#cleaning-up-registration-and-licensing-first) was deactivated. Under **Licenses → Manage Licenses (split/merge)**, I selected **VMware Cloud Foundation (cores)** and split off 16 cores as `VCF-Physical`.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/21-split-cores.webp" alt="Business Services split summary reducing the default VCF license from 128 to 112 cores and creating VCF-Physical with 16" caption="I split only the core allocation. The separate 128 TiB of vSAN stayed untouched." width="860px" height="auto" variant="technical" >}}

### Downloading just the two appliances {#vcfdt}

With vCenter in place, I needed two more appliances. [William Lam’s overview of the management components](https://williamlam.com/2026/08/password-certificate-backup-management-ui-api-for-vmware-vsphere-foundation-vvf-9-1.html) helped me identify the downloads for VCF Operations and the License Server.

I got the VCF Download Tool (VCFDT) from the [Broadcom Support Portal](https://support.broadcom.com/). William’s [macOS walkthrough](https://williamlam.com/2026/01/running-vcf-download-tool-vcfdt-on-apple-macos.html) and [VCF 9.1 cheat sheet](https://williamlam.com/2026/05/vcf-9-1-vcf-download-tool-vcfdt-cheatsheet.html) helped me run it on my Mac mini with [OpenJDK 21](https://formulae.brew.sh/formula/openjdk@21). His guide lists Windows and Linux as supported. The Mac setup is a lab workaround.

I used the download token from my [personal-use portal](https://support.broadcom.com/group/ecx/alpine-certificate) with VCFDT `9.1.2.0.25936684`. If your depot uses activation codes, see [Broadcom KB 443647](https://knowledge.broadcom.com/external/article/443647/download-token-has-been-replaced-by-acti.html).

In VCFDT, the components are `VROPS` for Operations and `VCF_LICENSE_SERVER` for the License Server.

<details>
<summary>List and download both bundles with PowerShell on macOS</summary>

I saved the download token in a private file with permissions set to `600`. At the prompt, enter the **path** to that file. These commands list both bundles first. Review the builds and sizes before uncommenting the download line and running the loop again.

```powershell
$env:JAVA_HOME = "$(brew --prefix openjdk@21)/libexec/openjdk.jdk/Contents/Home"
$env:CUSTOM_JAVA_PATH = $env:JAVA_HOME
$env:PATH = "$env:JAVA_HOME/bin:$env:PATH"

$vcfdt = Read-Host 'Full path to the extracted vcf-download-tool executable'
$depot = Read-Host 'Full path to the local depot directory'
$tokenFile = Read-Host 'Full path to the download token file'

foreach ($component in @("VROPS", "VCF_LICENSE_SERVER")) {
    $filters = @(
        "--depot-download-token-file=$tokenFile"
        "--vcf-version=9.1.2"
        "--component=$component"
        "--sku=VCF"
        "--type=INSTALL"
    )
    & $vcfdt binaries list @filters
    if ($LASTEXITCODE -ne 0) { throw "List failed for $component" }
    # After reviewing the list, uncomment to download
    # & $vcfdt binaries download "--depot-store=$depot" @filters
}
```

</details>

I found both virtual appliance files (OVAs) in `Depot/PROD/COMP`, about 3.82 GiB total.

## Deploying VCF Operations and the License Server with OVF Tool {#operations}

I copied [VMware OVF Tool](https://developer.broadcom.com/tools/open-virtualization-format-ovf-tool/latest/) from the VCSA installer to my Mac mini and ran it from PowerShell. For both appliances, I chose the `CL-Physical` cluster, the `01-Management` VM folder and `datastore1`.

I added DNS records for `ops01` and `license01` on the MikroTik and verified forward and reverse lookups from the Mac. Operations came first because I needed it to generate a one-time key for the License Server.

The Operations OVA defaulted to 4 vCPUs and 16 GB of RAM. I deployed `ops01` with `--deploymentOption=xsmall`, which cut both in half.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/23-operations-cli.webp" alt="OVF Tool completes the transfer, powers on ops01 and reports Deployment successful!" width="212px" height="auto" variant="technical" >}}

Once `ops01` powered on, I switched to the browser. To reach the [VCF Operations setup page](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-backup-and-restore/deploy-vcf-operations.html), wait for the appliance to finish booting and open `https://<primary-node-IP>/` using the IP address you assigned to the Operations VM.

On the **Get Started** page, I chose **New Installation** and configured `ops01` as the primary node of a single-node cluster.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/24-operations-setup.webp" alt="VCF Operations Initial Setup with New Installation between Express Installation and Expand an Existing Installation" width="590px" height="auto" variant="technical" >}}

The last page said **Finish** would start the cluster. After I clicked it, **Cluster Status** went from **Configuring** to **Not Started**. I clicked **Start VCF Operations** on the **System Status** page and confirmed the startup.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/25-operations-start.webp" alt="VCF Operations Cluster Status shows Not Started with the Start VCF Operations button" width="212px" height="auto" variant="technical" >}}

### Two extra settings in the License Server OVA

Once the status changed to **Going Online** on Monday night, I inspected the License Server OVA. OVF Tool flagged two settings it wouldn’t accept by default.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/27-extra-config.webp" alt="OVF Tool rejects vmGenCounter.enable and disk.EnableUUID as unsupported ExtraConfig keys" caption="OVF Tool stopped on vmGenCounter.enable and disk.EnableUUID." width="760px" height="auto" variant="technical" >}}

After reviewing [the extra configuration](https://knowledge.broadcom.com/external/article/432820), I used `--allowExtraConfig` for this OVA. I kept the signature and manifest checks in place. The example below runs OVF Tool directly from the mounted VCSA ISO.

```powershell
# Inspect the OVA without specifying a deployment target
$ovftool = '/Volumes/VMware VCSA/vcsa/ovftool/mac/ovftool'
$licenseOva = Read-Host 'Full path to the License Server OVA'
& $ovftool --allowExtraConfig $licenseOva
```

When I checked VCF Operations on Tuesday morning, **Cluster Status** showed **Online**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/28-operations-online.webp" alt="VCF Operations Cluster Status shows Online with a green indicator" width="212px" height="auto" variant="technical" >}}

### Deploying and pairing the License Server {#license-cli}

I switched from the administration screen to the VCF Operations product interface. To follow along, open `https://<operations-FQDN>/ui` using the fully qualified name of your Operations VM.

On my first sign-in, a second wizard walked me through the license agreement and the Customer Experience Improvement Program settings. I clicked **Finish** to install and configure the management packs.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/28b-operations-configuration.webp" alt="VCF Operations Configuration wizard on Ready to Complete, with the Finish button to install and configure management packs" width="490px" height="auto" variant="technical" >}}

From the dashboard, I opened **Manage → Licensing → Licenses & Registration**. On the **Version 9+** tab, I clicked **Start** under **Register & License VCF Operations**.

I’d already downloaded the OVA with VCFDT. What I needed from the **Add License Server** wizard was the one-time registration key in **step 3**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/28c-add-license-server.webp" alt="Add License Server steps for downloading the OVA, importing it into vCenter and copying the unique registration key in step 3" width="710px" height="auto" variant="technical" >}}

I passed that key to OVF Tool as `otk` when I deployed `license01`.

<details>
<summary>How I deployed license01 with OVF Tool and PowerShell</summary>

Use `$ovftool` and `$licenseOva` from the inspection step. Replace the sample addresses and domain, then check the vCenter inventory path, VM folder, port group and datastore.

The two OVAs use different property names. Operations took `ipv4_address` and `DNS`. The License Server took `ip0` and `dns`, with `license01` as the short hostname and the domain supplied separately. Check the spelling and capitalization against your OVA.

**The final command deploys and powers on a VM.** I’ve left it commented out. OVF Tool prompts for vCenter credentials. Use a trusted workstation and keep the key and logs private. [`-MaskInput`](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/read-host?view=powershell-7.5) hides what you type, but OVF Tool still receives the key in its process arguments.

```powershell
$target = 'vi://vc01.example.test/DC-Physical/host/CL-Physical'
$app = 'VCF_License_Server_Appliance'
$licenseOptions = @(
    '--name=license01'
    '--datastore=datastore1'
    '--diskMode=thin'
    '--vmFolder=01-Management'
    '--net:Network 1=VM Network'
    '--allowExtraConfig'
    '--prop:hostname=license01'
    "--prop:domain.$app=example.test"
    "--prop:searchpath.$app=example.test"
    "--prop:dns.$app=192.0.2.53"
    "--prop:ip0.$app=192.0.2.40"
    "--prop:gateway.$app=192.0.2.1"
    "--prop:netmask0.$app=255.255.255.0"
    '--prop:forceIpv6=False'
    '--prop:ipv6_type=Disabled'
    '--powerOn'
)

# After reviewing the settings, uncomment both lines to deploy.
# $otk = Read-Host 'One-time key from VCF Operations' -MaskInput
# & $ovftool @licenseOptions "--prop:otk=$otk" $licenseOva $target
```

Adding the `vi://` destination turns the OVA inspection into a deployment to the specified vCenter datacenter and cluster.

</details>

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/28a-license-cli.webp" alt="OVF Tool completes the transfer, powers on license01 and reports License Server deployed successfully!" width="322px" height="auto" variant="technical" >}}

Operations showed **Connected** and **Not Registered** on the same row. The key had paired `license01` with `ops01` locally. Registration with Broadcom was next.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/29-not-registered.webp" alt="License Server shows Not Registered under Registration Status and Connected under Connectivity to VCF Operations" caption="Connected to Operations, but still waiting for registration with Broadcom." width="870px" height="auto" variant="technical" >}}

## Registering in Connected mode {#register}

The management VMs on the MS-A2 have internet access, so I chose **Connected**. The isolated nested environment will have its own **Disconnected** registration.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/30-connection-mode.webp" alt="VCF Operations compares Connected registration and automated reporting with the manual file exchange in Disconnected mode" caption="Connected mode handles usage reporting automatically. The isolated lab will use the file exchange on the right." width="867px" height="auto" variant="technical" >}}

I started in Operations under **Manage → Licensing → Licenses & Registration**. If the [VCF Business Services console](https://vcf.broadcom.com/) asks you to import a file during Connected registration, use the link in the wizard shown below.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/31-activation-link.webp" alt="Operations registration wizard linking to Continue the process on VCF Business Services console above Enter Activation Code" caption="The link I needed was under Get Activation Code." width="940px" height="auto" variant="technical" >}}

1. In **Register & License VCF Operations**, follow **Continue the process on VCF Business Services console**.
2. Name the instance and generate the activation code. **Copy it before clicking Finish.** You can’t retrieve it afterward.
3. Back in Operations, mark **Get Activation Code** complete. Click **Start** beside **Enter Activation Code**, paste the code and finish registration.
4. Under **Add Licenses to License Servers**, follow the link back to Business Services. I selected only `VCF-Physical`.
5. Return to Operations, download the license file and check both tabs. **Licenses** showed 16 cores and **License Servers** showed my server as registered.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/32-license-downloaded.webp" alt="License File Downloaded dialog confirming 16 VCF-Physical cores and a February 22, 2027 expiration" caption="The green banner says I can now assign the license." width="980px" height="auto" variant="technical" >}}

The download token got me the software, the one-time key paired the appliances and the activation code registered Operations. Business Services now showed **Licensed**, with **0 of 16 cores** in use.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/33-zero-used.webp" alt="Business Services shows the registered VCF Operations instance as Licensed with zero of sixteen cores used" caption="All 16 cores were available. I hadn’t assigned them to a vCenter yet." width="880px" height="auto" variant="technical" >}}

## Getting from 0/16 to 16/16 cores {#assign}

Business Services had allocated 16 cores to the License Server. I still needed to [assign the primary license to vCenter](https://blogs.vmware.com/cloud-foundation/2025/06/24/licensing-in-vmware-cloud-foundation-9-0/) in Operations. That would cover vCenter and the ESX host it managed.

In Operations, I opened **Operate → Administration → Integrations → Accounts** and chose **Add Account → vCenter**. I entered the fully qualified name of `vc01` and my SSO credentials, kept **Default collector group**, validated the connection and clicked **Add**.

The new vCenter account showed **Stopped**. I opened its menu and chose **Start Collecting**. Then I selected the account and clicked **Activate Management**. The **Operational Actions** checkbox I’d selected during setup hadn’t enabled license management.

<div class="lab-product-gallery">
{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/35a-start-menu.webp" alt="Ellipsis menu for the stopped vCenter account with Start Collecting highlighted" caption="1. Open the menu on the vCenter row and select Start Collecting." width="600px" height="auto" variant="technical" >}}
{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/35b-activate-button.webp" alt="Activate Management button beside Add Account" caption="2. Select the account and click Activate Management above the table." width="315px" height="auto" variant="technical" >}}
</div>

**Activate Management** opened a second dialog. It listed the required `Global.Licenses` and Extension privileges, along with membership in the `LicenseService.Administrators` SSO group.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/36-activate-management.webp" alt="Activate license and vSphere Client plug-in management dialog with one eligible vCenter 9.1.2 system selected" caption="I selected vc01 and clicked Activate. The wizard says to allow up to 15 minutes." width="870px" height="auto" variant="technical" >}}

Once the account showed **Collecting**, I went back to **Licensing → Licenses & Registration → Version 9+**. My host showed up about six minutes after activation.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/37-in-evaluation.webp" alt="Asset License Status shows one ESX host and all 16 of its cores in evaluation" caption="I was happy to see Evaluation here. Operations could finally see the MS-A2 and all 16 of its cores." width="940px" height="auto" variant="technical" >}}

If the connection validates but vCenter never appears, check DNS **from Operations** as well as your workstation. [Broadcom KB 455949](https://knowledge.broadcom.com/external/article/455949) walks through that check.

Under **vCenter Systems**, I selected `vc01`, clicked **Assign Primary License**, chose `VCF-Physical` and clicked **Assign**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/38-assign-primary.webp" alt="Assign Primary License dialog with VCF-Physical selected for one vCenter system" caption="The target here is the vCenter that manages the MS-A2." width="600px" height="auto" variant="technical" >}}

Operations now showed **16 cores in use, zero unlicensed** and **Yes** under **Fully Licensed**. Right beside it was **1 issue**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/39-fully-licensed.webp" alt="VCF-Physical shows 16 primary cores used, zero unlicensed, Fully Licensed Yes and one issue" width="1000px" height="auto" variant="technical" >}}

## The expiration warning and Refresher 2 {#refresher}

I clicked **1 issue**. Monday’s warning was about the host evaluation. This one was about my subscription expiring on **February 22, 2027**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/40-expiration-warning.webp" alt="Warning that the VCF-Physical subscription expires on February 22, 2027" caption="The date matched the one in the VCF Business Services console." width="820px" height="auto" variant="technical" >}}

[VCF 9.1 Connected mode](https://blogs.vmware.com/cloud-foundation/2026/05/18/vcf-9-1-licensing-programmatic-centralized-and-built-to-scale/) refreshes the local license file every 24 hours. Renewing my VMUG personal-use entitlement is a separate process. When I checked the **VCP-VCF Admin** card in the [home lab license portal](https://support.broadcom.com/group/ecx/alpine-certificate), it showed **February 21, 2027**.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/41-refresher-one.webp" alt="VCP-VCF Admin personal-use card for VCF-CLD-FND with 128 cores, Refresher 1 and an expiry of February 21, 2027" caption="Refresher 1 showed February 21, 2027. Business Services and Operations both showed February 22." width="675px" height="auto" variant="technical" >}}

I can’t explain the one-day difference, so I’m using the earlier date. I’d [earned my VCP-VCF](/vcf/my-certifications-journey-toward-broadcom-knights-eligibility/) on February 22, 2025, and already passed Refresher 1. Splitting the license hadn’t restarted the clock.

Steps 10 and 11 of [Eric Nielsen’s VMUG Advantage guide](https://blogs.vmware.com/code/2025/03/19/vmug-advantage-home-lab-license-guide/) cover active membership and the 60-day refresher window. On December 29, I was inside that window by either date.

### Finding VMware Cloud Foundation 9.0 Refresher 2

1. I found my refresher access code in the email from VMUG Advantage.
2. On [Broadcom’s certification page](https://www.broadcom.com/support/education/vmware/certification), I selected **Register for an exam** with the account tied to my certification.
3. In CertMetrics, I chose **Schedule your exam**. That took me to [Pearson VUE](https://www.pearsonvue.com/us/en/broadcom.html), where I selected **Access Code** and entered the code from VMUG.
4. I registered for **VMware Cloud Foundation 9.0 Refresher 2** (`REV0-22.25`). Yes, it still said 9.0 even though I’d just deployed 9.1.2.

{{< lab-product-image src="/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/42-refresher-two-result.webp" alt="Result confirming a pass on VMware Cloud Foundation 9.0 Refresher 2 with a score of 456 against 300 required" caption="December 29, 2026. I scored 456. The passing score was 300." width="800px" height="auto" variant="technical" >}}

**I passed Refresher 2.** As of December 29, I’m still waiting to see a new expiration date and whether the 16/112 split carries forward. I’ll verify both allocations in Business Services against the personal-use portal and Operations.

**Update, December 30, 2026.** The renewed 128 cores landed in Default. My 16-core split still had the original expiration date. I wrote up [how I found the 2028 subscription and changed vCenter’s primary license](/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/).

## What’s running on the MS-A2 now {#results}

ESX and vCenter are both on **9.1.2.0100**, with all 16 physical cores licensed.

The 1 TB Samsung handles memory tiering. The 4 TB drive is available for nested VCF. The three management VMs on `datastore1` share the 2 TB drive with ESX. Together they use **6 vCPUs and 26 GB of RAM**.

| Management VM | Build | vCPU | RAM |
| --- | --- | ---: | ---: |
| vCenter Server (Tiny) | 26005978 | 2 | 14 GB |
| VCF Operations (Extra Small) | 25946717 | 2 | 8 GB |
| VCF License Server | 25946723 | 2 | 4 GB |

I can now [rebuild the nested management domain](/homelab/vcf-9-1-1-single-node-homelab/) without taking the physical host’s licensing services down with it. All three management VMs still depend on that one 2 TB drive.

## What we’re doing next {#next}

Before we start the **air-gapped nested VCF deployment**, I want to test a restore from an off-host backup and see how the 4 TB drive holds up under load.

We’ll separate the download staging network from the isolated lab. The VLAN 4095 trunk alone doesn’t give us an air gap. Inside the lab we’ll set up DNS, NTP, certificate trust and an offline software depot, then build the nested management domain on `nested-vcf` and work through disconnected licensing.

Once VCF is running, we’ll set up Supervisor, [vSphere Kubernetes Service](https://github.com/vmware/vsphere-supervisor/blob/main/airgapped/air-gapped-vcf91.md) and [Harbor](https://goharbor.io/), our internal image registry.

In May, I [deployed Vaultwarden from Harbor in an air-gapped VCF 9.0 environment](/vcf/after-the-supervisor-vks-harbor-airgapped-vcf9/). In my [last home lab walkthrough](/homelab/vcf-9-1-1-tepless-vks-nested-esxi-to-nginx/), I tested persistent storage and opened NGINX from my Mac. I want to combine those two tests here.

We’ll have a fresh Kubernetes worker with no internet access pull a BusyBox image by digest from Harbor. We’ll check the registry logs and outbound traffic to confirm where the image came from.

The first pod will write its ID to a file on a 1 GiB [persistent volume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) and serve it through a private [LoadBalancer Service](https://kubernetes.io/docs/concepts/services-networking/service/). Then we’ll replace the pod, keeping the same Service and volume. If the file already exists, the new pod will read it without overwriting it.

When I refresh the page on my Mac, I want to see the **original pod’s ID at the same IP address**, even though `kubectl` shows a new pod running.
