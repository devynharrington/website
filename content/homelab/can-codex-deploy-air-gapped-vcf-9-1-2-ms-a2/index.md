+++
title = "How Did Codex Deploy VCF 9.1.2 Inside a Lab It Couldn’t Reach Over the Network?"
date = "2027-01-01"
draft = false
slug = "can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2"
author = "Devyn Harrington"
description = "How Codex used VMware Tools Guest Operations to help deploy VMware Cloud Foundation 9.1.2 on one MS-A2 when my Mac mini had no network route into the lab."
images = ["/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/00-featured-codex-304-of-304.png"]
showHero = false
keywords = ["VCF 9.1.2 offline deployment", "VMware Tools Guest Operations", "VMware Cloud Foundation Installer", "Codex Mac mini", "MINISFORUM MS-A2", "VCF Download Tool", "TEP-less VLAN-backed VPC", "air-gapped home lab"]
tags = ["Home Lab", "VMware Cloud Foundation", "VCF 9.1", "Codex", "MINISFORUM MS-A2", "Air-Gapped", "NSX", "vSAN", "Automation"]
categories = ["Home Lab"]
showDate = true
showReadingTime = true
showWordCount = false
showTableOfContents = true
technicalWalkthrough = true
enableCodeCopy = true

[[resources]]
src = "00-featured-installer.webp"
name = "installer-welcome.webp"
+++

<link rel="stylesheet" href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/story.css">
<script defer src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/gallery.js"></script>

I staged nearly **78 GB** of software for this deployment. The file I was most interested in getting back was **37 bytes**.

My Mac mini had no network route to the Ubuntu VM on my MINISFORUM MS-A2. I’d designed it that way.

So how could Codex run scripts inside Ubuntu from that same Mac and help me deploy VMware Cloud Foundation (VCF) 9.1.2?

The answer was **[VMware Tools Guest Operations](#guest-operations)**. My Mac could reach vCenter and the physical ESX host over Ethernet. Through them, Codex could ask VMware Tools inside Ubuntu to run commands and move files. That little file held a random ID. It came back byte for byte.

I’d just [recovered my 4 TB NVMe drive and rebuilt vCenter](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/), then [renewed my VCF license through VMUG Advantage](/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/). Now I wanted to see how far Codex could get with me following along from my iPhone.

**It worked.** The original Installer job finished all 304 tasks. What surprised me was how much smoother the deployment went once I’d done the homework up front.

<figure class="ms-shot" data-seq="160" id="completion">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/installer-result-details.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/installer-result-details.webp" class="nozoom" width="1212" height="438" loading="lazy" decoding="async" alt="The VCF Installer confirms a successful deployment with green checks for the final five milestones and 18 of 18 tasks complete for VCF Management Services."></a>
<figcaption>The last five of seven milestones in my VCF 9.1.2 deployment on a single MS-A2.</figcaption>
</figure>

## The plan {#plan}

I’d already taken [a connected VCF 9.1.1 lab all the way to NGINX](/homelab/vcf-9-1-1-tepless-vks-nested-esxi-to-nginx/). This time I wanted to [simulate an air gap](#isolation) and build the **management domain**, where vCenter and NSX run, without giving its VMs internet access.

I’d run ESX inside virtual machines on my physical host. That’s what I mean by *nested*. I’d test one host before building the rest.

I used custom scripts for the deployment. You can try two of the checks offline with the [starter kit](#starter-kit).

## 1. Protecting the only host I had {#physical}

If I broke the management network on the MS-A2, I’d lose the connection Codex would need to help me fix it.

| What I used | What it did |
| --- | --- |
| [MS-A2 with a Ryzen 9 9955HX and 128 GB DDR5](/homelab/getting-128gb-ddr5-working-on-the-minisforum-ms-a2-9955hx/) | One physical ESX 9.1.2 host with 16 cores |
| Three Samsung 990 PROs | 2 TB for ESX and physical management, 1 TB for [memory tiering](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#tiering), 4 TB for media and nested VMs |
| Physical vCenter 9.1.2, VCF Operations and License Server | Stayed online independently of the nested lab |
| Mac mini and iPhone | Codex on the mini, progress and approvals on the phone |
| Windows laptop | Additional Kubernetes downloads for the next build |
| Authorized VCF downloads | VCF Download Tool, 9.1.2.0 installation bundles and SDDC Manager appliance |
| Local installation media | Nested ESX 9.1.0.0 appliance, ESX 9.1.2 ISO and Ubuntu Server 24.04.5 |

I exported the ESX configuration and backed up vCenter to a temporary SFTP server on the mini. I checked the 12 files in the encrypted backup. I still owe myself a restore test and independent backups of the other appliances.

<figure class="ms-shot" data-seq="7">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-007.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-007.webp" class="nozoom" width="1084" height="232" loading="lazy" decoding="async" alt="ESX lists two VMFS 6 datastores. The larger datastore shows 3.64 TB free."></a>
<figcaption>The recovered datastore had room for the media and the lab.</figcaption>
</figure>

**This is an experimental lab.** Check your recovery plan, supported hardware and free capacity before reusing my numbers.

## 2. What I gave Codex {#codex}

People ask why I keep coming back to ChatGPT. I’ve used it since 2022. I’ve tried Claude and Grok and even bought a MacBook Air with 32 GB of RAM to experiment with Llama, Gemma and Qwen locally.

I came up through networking and systems administration. Now I can get a web app idea running in minutes and use Codex to work on this site. That’s a big part of why I keep my ChatGPT Pro subscription.

On the mini, I used Codex with the ChatGPT desktop app. I considered Sol and picked [GPT-6.3 Astra on High](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt) to balance troubleshooting across several appliances with [credit usage](https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt).

### The first thing I’d ask for

I gave Codex a dedicated project with my build notes, network diagram, scripts, file inventory and a list of what to leave alone. Here’s how I’d start again.

> Start with a read-only plan for a nested VCF 9.1.2 management domain on one MS-A2. Read my design, inventory and earlier scripts. List missing media, dependencies and assumptions. Show me which machine will run each step and how you’ll verify it.
>
> Leave physical management and licensing intact. Keep the nested switch isolated. Plan one pilot host first. Stop for my approval before making changes.
>
> If a request times out, read the original task by ID before proposing a retry. Keep a checkpoint after each step. Never include credentials in the log.

I handled portal sign-ins and approved network changes, the storage exception and deployment retries. Codex recorded **351 checkpoints** so we could pick up from the last verified change.

<details>
<summary>How I organized the project and split the work between machines</summary>

Here’s a simplified version of my working folders.

```text
Reference/    Previous walkthroughs and original scripts
Plans/        Network, sizing and versioned specifications
Scripts/      Mac tools and Inside912/ Python clients
Tests/        Checks to run before touching the lab
Staging/      Installation media and transfer tools
Validation/   File hashes, inventories and results
Evidence/     Private screenshots
Recovery/     Protected backups
```

[William Lam’s PowerShell automation](https://github.com/lamw/vcf-fleet-automated-lab-deployment) informed my earlier design. We kept the originals intact. A new PowerShell script used PowerCLI 9.1.2 to prepare a proposed VM configuration offline. Separate code called the vSphere APIs to import the appliance and verify its disks and adapters before power-on.

Inside the lab, Python clients on Ubuntu talked to the VCF Installer. The Mac never needed a route to that appliance.

</details>

### Following along from my iPhone

I could ask Codex to investigate a warning from my phone. Credentials still meant a trip back to the mini until we set up a Keychain helper for monitoring.

<details>
<summary>How to connect the phone and what Keychain handled</summary>

1. Sign in to the same ChatGPT account and workspace on both devices. Start [mobile pairing](https://learn.chatgpt.com/docs/remote-connections) in the Mac app and scan the QR code with your iPhone. Keep the Mac awake, online and signed in.
2. Open Codex in ChatGPT on your phone. Some versions call it [Remote](https://developers.openai.com/blog/mastering-codex-remote-for-engineering). Select the Mac and the existing conversation. Ask for the last completed check before approving any changes.
3. Keep sign-ins local. Late in the build I entered credentials through a private prompt into a dedicated [macOS Keychain](https://developer.apple.com/documentation/technotes/tn3137-on-mac-keychains) item. A custom, locally signed Swift helper and Python worker could check physical health and follow the original job.

Two health checks and one authenticated Installer check worked without retyping passwords. I tested with the keychain unlocked. I haven’t tested screen lock or reboot. You can follow the build with manual sign-ins.

</details>

### Try the checks before connecting a host {#starter-kit}

[Download the MS-A2 lab starter kit (ZIP)](/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/ms-a2-lab-starter.zip)

You’ll get a sample prompt, network worksheet, JSON fragment and two read-only Python scripts with test data. The kit contains no credentials, VMware binaries or deployment code.

<details>
<summary>Run both examples offline</summary>

Unzip the kit, open a terminal in `ms-a2-lab-starter` and use Python 3.9 or newer.

```sh
python3 Scripts/check_media.py Plans/media.csv Reference
python3 Scripts/check_bundles.py Plans/required.txt Validation/page-*.json
```

You should see one verified file and **2/2 requested bundles successful** across three rows. Try the second command with only `Validation/page-1.json`. It should stop on the incomplete inventory. That’s exactly the behavior I wanted before trusting an import.

</details>

## 3. Moving 78 GB through a Mac with 23 GiB free {#media}

I had a space problem on the mini and a freshly recovered 4 TB drive at the other end of the Ethernet cable.

Codex used the [VCF Download Tool](https://williamlam.com/2026/05/vcf-9-1-vcf-download-tool-vcfdt-cheatsheet.html) to list the **INSTALL** bundles for 9.1.2.0. I handled the registration in [VCF Business Services](https://vcf.broadcom.com/) when we needed additional artifacts.

I used the catalog IDs to split the download into batches. For each file, Codex checked the size and SHA-256 digest, uploaded it to the ESX datastore over HTTPS, then read it back and checked it again. Only then could we clear that local duplicate.

Then came the part I’d borrow for any future offline build. The Mac read the staged files in chunks and wrote the disc image straight back to the datastore. The datastore needed room for both copies. Once we’d verified the ISO, we could attach it to a VM as a read-only DVD.

<figure class="ms-shot" data-seq="0.5">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/media.svg"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/media.svg" class="nozoom" width="1600" height="1190" loading="lazy" decoding="async" alt="Three media collections from macOS and Windows, with the installation files presented to both Ubuntu and the VCF Installer."></a>
<figcaption>Only the first collection was needed to deploy the management domain.</figcaption>
</figure>

<details>
<summary>How to check the media and separate the Kubernetes downloads</summary>

My Download Tool build was `9.1.2.0.25936684`. On an authorized download station, check `vcf-download-tool binaries list --help` for your version’s authentication options. My selection was VCF, automated installation, 9.1.2.0 and INSTALL. Keep the requested bundle IDs for the import check.

I staged **48 INSTALL files for 16 components**, plus the ESX and Ubuntu ISOs. Additional metadata went on a separate disc. Compare both digests to a trusted catalog. This macOS example assumes you have the original and a fresh copy read back from storage.

```sh
shasum -a 256 original/file.ova readback/file.ova
```

For the next project, my additional download yielded 40 verified files and zero container image payloads. Registry authorization had failed. On a connected Windows laptop I used the public references in [VMware’s migration script](https://github.com/vmware/vsphere-supervisor/blob/main/airgapped/scripts/oci_image_depot_migrator.py), its download-only workflow, `imgpkg` and [Broadcom’s public library](https://wp-content.broadcom.com/v2/latest/lib.json).

<figure class="ms-shot" data-seq="27">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-027.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-027.webp" class="nozoom" width="1300" height="327" loading="lazy" decoding="async" alt="Local audit showing 40 verified files and zero image payload files."></a>
<figcaption>All 40 files verified. The image directories were empty.</figcaption>
</figure>

The mini read 115 container archives, eight metadata files and 12 VM template files from a read-only share, then verified all 135 copies. Both additional discs stayed detached. The exact release listing offered VKS 3.7.1. I staged 3.7.2+v1.36 from the wider 9.1 catalog for testing. The standard packages were 3.7.0. I still need to verify the Supervisor pairing, signatures and the [supported import path](https://github.com/vmware/vsphere-supervisor/blob/main/airgapped/air-gapped-vcf91.md).

</details>

## 4. Building a network with no way out {#isolation}

I left the management switch alone and created a second standard switch with **no uplinks, VMkernel adapters or bridge**. A virtual router allowed selected traffic between the infrastructure and management VLANs. It had no WAN connection or NAT.

### How Codex got inside the lab with Guest Operations {#guest-operations}

The “guest” in [VMware Tools Guest Operations](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.vm.guest.GuestOperationsManager.html) is the operating system inside a VM. Mine was Ubuntu.

With the right vSphere permissions and an Ubuntu login, Codex could copy a script into that VM, start it and copy the results back. **Ubuntu made the network connection to the VCF Installer from inside the lab.** For maintenance on other VMs, we used the vSphere console and mounted media.

<figure class="ms-shot" data-seq="0">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/architecture.svg"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/architecture.svg" class="nozoom" width="1600" height="1500" loading="lazy" decoding="async" alt="Connected Mac mini and physical management above a switch with no uplinks on the MS-A2. Four VLANs separate infrastructure, management, vMotion and vSAN."></a>
<figcaption>I allowed Guest Operations only on the Ubuntu workstation. The two switches stayed separate.</figcaption>
</figure>

That’s why I call this a **simulated air gap**. The networks were isolated, but files could still travel both ways through the shared hypervisor. Some environments require [physical separation](https://csrc.nist.gov/glossary/term/air_gap).

| VLAN | What I put there |
| --- | --- |
| 100 | Ubuntu admin workstation, DNS, time, private certificate authority and HTTPS file server |
| 110 | Nested ESX management, standalone Installer and management appliances |
| 120 | vMotion between hosts |
| 130 | vSAN storage traffic |

Ubuntu and the Installer used access port groups on VLANs 100 and 110 respectively. The nested hosts needed several VLANs, so I connected them to an isolated trunk (VLAN 4095). Each host tagged its management traffic with VLAN 110.

### My 37-byte test

I started with Ubuntu on VLAN 100. VMware Tools answered almost immediately, but it was running from the installation ISO. Codex checked my [autoinstall configuration](https://canonical-subiquity.readthedocs-hosted.com/en/latest/reference/autoinstall-reference.html) against the schema on that disc. Removing an empty list of user groups let setup finish.

Once we detached the ISO and booted from disk, Codex ran a harmless command in Ubuntu successfully. Then it sent in that **37-byte file** and copied it back. The SHA-256 hashes matched. We could get a script in, run it and get the results back.

<details>
<summary>What I checked before bringing up ESX</summary>

I staged the packages locally, used dnsmasq for DNS and chrony for time, and checked the following from inside the isolated network.

- A full hostname resolved to its intended address and a reverse lookup returned the expected name.
- Clients selected the internal time source and reported synchronization.
- The HTTPS server allowed an authorized read and rejected an anonymous read and a write.
- The workstation reached its permitted services and had no route to the internet.

<figure class="ms-shot" data-seq="24">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-024.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-024.webp" class="nozoom" width="1300" height="240" loading="lazy" decoding="async" alt="Local cloud-init test comparing the empty groups list with the field omitted."></a>
<figcaption>My local test caught the empty groups list.</figcaption>
</figure>

</details>

## 5. Testing one nested ESX host first {#pilot}

I started with the nested ESX **9.1.0.0** appliance, build **25370933**. It had no embedded publisher signature, so we checked its manifest and where it came from.

We enabled nested virtualization and checked the disks and network connections before power-on. The first host looked fine in the console. On VLAN 110, though, the router couldn’t resolve its Ethernet address. I saw **14 packets headed for the host’s HTTPS port and zero replies**.

The MAC addresses matched in vCenter and ESX. Traffic started flowing after a full power cycle of the VM.

Now Ubuntu could reach the host, but its certificate covered only the short name. I corrected the hostname and DNS suffix, backed up the certificate and generated a replacement. The full name matched. Ubuntu still didn’t trust the issuer, so I verified the replacement against the ESX console and trusted it just for that test.

Once the Host Client responded and ESX selected its time source, we checked the next three VMs and started them one at a time.

## 6. Loading the Installer and deploying VCF {#deploy}

I deployed the standalone VCF Installer on the physical host using the **9.1.2.0 SDDC Manager OVA**, build **25936686**. Codex used headless Firefox on Ubuntu to capture the Installer screens before I’d even installed a desktop.

<figure class="ms-shot" data-seq="93">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/00-featured-installer.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/00-featured-installer.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="VMware Cloud Foundation Installer welcome screen showing No Depot Connection."></a>
<figcaption>The Installer before the local upload.</figcaption>
</figure>

My Ubuntu workstation had a 64 GiB disk. The INSTALL files alone occupied 68.06 GiB. I mounted the media read-only and ran the Linux VCF Download Tool’s upload from Ubuntu.

It took three tries. The first left the inventory empty. We added six missing metadata paths. On the second attempt, the upload still reported missing files. I could open them from Ubuntu, but **could the service on the Installer open them?**

We attached the discs to the appliance, made a separate local copy with matching paths and checked every file as the service account. The next upload finished in 34 minutes.

<figure class="ms-shot" data-seq="96">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-096.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-096.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Binary Management marks VMware Cloud Foundation 9.1.2.0 as Downloaded with no depot configured."></a>
<figcaption>The release showed Downloaded with both depots unconfigured.</figcaption>
</figure>

<details>
<summary>How I verified the 16 bundles before starting the wizard</summary>

I used [this offline depot example](https://blogs.vmware.com/cloud-foundation/2026/11/16/building-a-vcf-9-1-installer-depot-offline-without-a-download-token/) for the directory layout. My 9.1.2 run needed 48 installation files and 13 metadata paths. The product version catalog and vCenter upgrade metadata were the ones the service couldn’t read.

From an authenticated Installer client, [GET /v1/bundles](https://developer.broadcom.com/xapis/vcf-installer-api/latest/v1/bundles/get/) returned 375 entries. Of those, 26 showed `SUCCESSFUL`. I compared each requested ID with `elements[].id` and its `downloadStatus` across every page. All **16 of 16** matched.

That’s what the starter kit’s second script checks. Use your own ID list and a complete set of saved pages from one inventory. Keep the responses private.

</details>

### Why I went back to three hosts

I chose a new fleet with fresh components, **Simple** deployment and **Small** sizing. I deferred VCF Automation. I shared the ESX management network with VM and VCF management and chose [VLAN-backed VPCs](https://williamlam.com/2026/09/vcf-9-1-1-simplified-vsphere-kubernetes-service-vks-using-vlan-backed-vpcs-without-nsx-tunnel-endpoints-teps.html) so the design wouldn’t need host tunnel endpoints.

<figure class="ms-shot" data-seq="108">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-108.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-108.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="VLAN backed VPC selected with management traffic on the shared ESX network."></a>
<figcaption>Selecting VLAN backed VPC removed the overlay gateway settings.</figcaption>
</figure>

The Installer wanted **52 vCPUs, 155 GB of RAM and 6,748 GB of virtual disk**. My preferred three-host layout gave me only 48 vCPUs at 16 each. Increasing that to 24 each gave me 72, enough for the recommended 20% buffer. I powered off the fourth host as a spare.

| Per active nested host | My final allocation |
| --- | --- |
| Compute | 24 vCPUs and 128 GiB of memory |
| Virtual disks | 32 GiB boot, 128 GiB data and 3,000 GiB thin-provisioned capacity |
| Networking | Two VMXNET3 adapters on an isolated trunk, two spares disconnected |

How could I assign 384 GiB of memory on a machine with 128 GB of RAM? [NVMe Memory Tiering](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#tiering) gave ESX another 503 GiB on the 1 TB SSD. I watched both tiers, ballooning and swap as we added load.

### How 0 GB became a billion

I was looking at my iPhone trying to figure out how three hosts with a 3,000 GiB disk each could have **0 GB of storage**.

Codex repeated the sizing calculation on the same hardware, changing only the [vSAN ESA disk eligibility setting](https://developer.broadcom.com/xapis/vcf-installer-api/latest/data-structures/VsanEsaConfig/). This time the Installer came back with **1,073,741,823 GB**.

I’m pretty happy with the Samsung 990 PRO, but it’s still a 4 TB drive.

I treated that billion as a placeholder. The [non-certified NVMe option](https://williamlam.com/2026/09/10-exciting-enhancements-in-vmware-cloud-foundation-9-1-1.html) changed which disks qualified. Those thin disks could still outgrow the drive, so I kept a 400 GiB free-space minimum on the datastore.

### From the wizard to the Installer API

I used **Review Prerequisites → Download as JSON Template** to check how 9.1.2 organized its settings. Codex sent a Python script into Ubuntu through Guest Operations. It built the full specification with my host, network and storage details and submitted it for validation. The starter kit illustrates one field.

<details>
<summary>Check the template, trunk and preflight results</summary>

With `jq` installed, run this against your private template.

```sh
jq -er '.nsxtSpec.overlayVtepSpec.vtepType' template.json
```

For my design I expected `NO_IP`. My old script looked one level deeper under `vpcSpec`. The setting describes intent. I still need to inspect the deployed NSX transport nodes after a DHCP warning.

<figure class="ms-shot" data-seq="111">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-111.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-111.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Review Prerequisites page with Download as JSON Template and the three-host resource minimums."></a>
<figcaption>The wizard recommended a 20% buffer above these minimums.</figcaption>
</figure>

I reserved the management names, including the License Server’s full DNS name, and checked for address conflicts. After testing a spare adapter, I moved the active adapters to a dedicated trunk group. Only that isolated group allowed promiscuous mode and forged transmits so VMs behind the hosts could communicate. That increases visibility inside the lab.

| [Validation](https://developer.broadcom.com/xapis/vcf-installer-api/latest/v1/sddcs/validations/post/) | Passed | Warnings | Failed |
| --- | ---: | ---: | ---: |
| Initial run | 11 | 4 | 1 |
| Set `skipHclAutoDiskClaim` to `true` | 13 | 3 | 0 |
| Allowed specific internal pings and tracked replies | 15 | 1 | 0 |

</details>

Once we allowed the required internal pings, 15 checks passed. I accepted the remaining vSAN hardware warning.

With my approval, Ubuntu sent one deployment request to the [Installer API](https://developer.broadcom.com/xapis/vcf-installer-api/latest/v1/sddcs/post/) at **9:44 p.m. Eastern on New Year’s Eve**. We saved the job ID. We were going to need it.

## 7. Recovering the same deployment twice {#troubleshooting}

### The vMotion gateway I fixed twice

The new vCenter and SDDC Manager were up. Then **Generate VCF Domain Runtime Data Model** failed while configuring the vSphere cluster.

The vMotion network was missing a gateway value. I added the address we’d reserved for VLAN 120 to the saved Installer specification and retried the job.

<figure class="ms-shot" data-seq="136">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-136.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-136.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Generate VCF Domain Runtime Data Model fails again with 54 of 133 cluster tasks complete."></a>
<figcaption>The same task failed after I changed the saved specification.</figcaption>
</figure>

Codex compared what I’d submitted with what SDDC Manager was using.

| Where we looked | vMotion gateway |
| --- | --- |
| Saved Installer specification | Present |
| Live network pool in SDDC Manager | Empty |

SDDC Manager had already created the pool. I corrected the one field in the live record and verified that all six address allocations and the vSAN network were unchanged. We didn’t add a router interface.

<figure class="ms-shot" data-seq="138">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-138.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-138.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The cluster stage reaches 91 of 133 tasks and starts applying VLAN tags."></a>
<figcaption>The cluster reached 91 of 133 tasks after the live pool correction.</figcaption>
</figure>

The cluster finished **133 of 133** tasks. NSX finished **91 of 91**.

<details>
<summary>How I decided when to retry and when to leave it alone</summary>

The first retry returned HTTP 200. Our client expected 202 and stopped. Reading the original job showed that the retry was already underway.

These are the read-only requests I’d keep handy in an authenticated Installer client. Use the ID returned for each operation.

- [GET /v1/sddcs/validations/{id}](https://developer.broadcom.com/xapis/vcf-installer-api/latest/v1/sddcs/validations/id/get/) for the preflight result.
- [GET /v1/sddcs/{id}](https://developer.broadcom.com/xapis/vcf-installer-api/latest/v1/sddcs/id/get/) for the deployment. Check `status` and `sddcSubTasks` before deciding to retry.

</details>

Shortly after midnight, the updates stopped. The Installer certificate had changed. Codex checked the replacement against the verified issuer and reconnected. The job was already five tasks into the next milestone.

From my phone, a stopped monitor looked a lot like a failed deployment. This time the best thing I could do was let it run.

### Why Telemetry failed on a local download

By New Year’s morning we’d finished six milestones. I added the GNOME desktop to Ubuntu from offline packages so I could use Firefox myself through the vCenter web console.

When Telemetry failed, my first thought was that something was trying to reach the internet. I asked Codex to check the exact package URL.

It pointed right back to **the Installer**.

<figure class="ms-shot" data-seq="149">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-149.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-149.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The Installer shows a failed Telemetry task with a retry option."></a>
<figcaption>The failed task identified the package to test. I’ve hidden the internal details.</figcaption>
</figure>

We tried the same file two ways. By DNS name, all 135,106,281 bytes downloaded and matched the catalog. When we used the IP address from the failed task, TLS verification stopped before the download started.

The certificate covered the name and omitted the IP. A diagnostic retry failed on the same URL. We kept the lab isolated, repaired the certificate, verified the download both ways and retried the original job.

<details>
<summary>How to compare both endpoints and what I changed in this lab</summary>

These example requests keep [certificate verification](https://curl.se/docs/sslcerts.html) enabled. On an authorized internal client, substitute your trusted CA file, the two identities of the same server and the exact package path. Keep any required authentication private.

```sh
curl --cacert ca.pem -fsSI https://installer.example.test/package
curl --cacert ca.pem -fsSI https://192.0.2.10/package
```

These check headers. A successful HEAD request still leaves the full download and hash check to do. My IP test failed with OpenSSL error 64.

After backing up the certificate material, we generated a signing request on the Installer with both identities in the subject alternative names. The nested vCenter’s VMware Certificate Authority signed it. The private key stayed on the Installer.

After reloading NGINX, we verified both full downloads against the catalog. The retry produced HTTP 200 for HEAD and GET. I’d get version-specific support guidance before replacing a live Installer certificate outside this lab.

</details>

<figure class="ms-shot" data-seq="157">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-157.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-157.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Successful Telemetry tasks followed by Identity Broker installation in progress at six of 19."></a>
<figcaption>Telemetry passed and Identity Broker started.</figcaption>
</figure>

## All 304 tasks completed {#results}

By **4:29 p.m. Eastern on January 1**, the original Installer job reported `COMPLETED_WITH_SUCCESS`. I liked the way Codex put it.

<figure class="ms-shot" data-seq="158" id="codex-result">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/codex-deployment-summary.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/codex-deployment-summary.webp" class="nozoom" width="760" height="413" loading="lazy" decoding="async" alt="Codex says “We did it!” and reports 304 of 304 tasks complete for the VCF 9.1.2 management domain."></a>
<figcaption>All seven milestone counts in the Codex update match the Installer API.</figcaption>
</figure>

Later that afternoon I opened the Installer in Firefox on Ubuntu to see for myself.

<figure class="ms-shot" data-seq="159">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/installer-result-home.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/installer-result-home.webp" class="nozoom" width="1132" height="248" loading="lazy" decoding="async" alt="VCF Installer shows No Depot Connection alongside Previous deployment completed successfully."></a>
<figcaption>“No Depot Connection” and “Previous deployment completed successfully” on the same page.</figcaption>
</figure>

When I clicked **View Details**, I got the [completion screen at the top of this post](#completion). The Installer reported 7 hours and 46 minutes for Management Services alone.

<details>
<summary>Read the milestone counts as text</summary>

| Milestone | Successful tasks |
| --- | ---: |
| vCenter | 14 / 14 |
| SDDC Manager | 18 / 18 |
| vSphere cluster | 133 / 133 |
| NSX | 91 / 91 |
| VCF Management Platform | 15 / 15 |
| Operations appliance | 15 / 15 |
| VCF Management Services | 18 / 18 |
| **Total** | **304 / 304** |

The in-progress screen showed 19 tasks for Management Services. The final screen and API agreed on 18. I don’t know why the count changed. Telemetry, Identity Broker and Salt Server all completed.

</details>

The physical host still had a red CPU alarm. Over one hour, the virtual CPUs on one nested host spent an average of **15.5%** of their time [waiting to run](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/cpu_counters.html). At the last check I had about 1,825 GiB free on the datastore and saw no memory ballooning or swapping. I stopped there.

### More screenshots from the build {#gallery}

Open any image and use the arrows to step through the build in order.

<details class="ms-roll"><summary>Physical checks and offline media (10)</summary>
<div class="ms-grid">
<figure class="ms-shot" data-seq="1">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-001.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-001.webp" class="nozoom" width="1600" height="680" loading="lazy" decoding="async" alt="The physical vCenter landing page answered over HTTPS before I started the build."></a>
<figcaption>Physical vCenter welcome page</figcaption>
</figure>
<figure class="ms-shot" data-seq="2">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-002.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-002.webp" class="nozoom" width="1154" height="405" loading="lazy" decoding="async" alt="Filtered Download Tool list of VCF 9.1.2.0 INSTALL entries and sizes."></a>
<figcaption>Installer catalog and component sizes</figcaption>
</figure>
<figure class="ms-shot" data-seq="4">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-004.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-004.webp" class="nozoom" width="1154" height="293" loading="lazy" decoding="async" alt="The Ubuntu package manifest helped me check what I could install without a mirror."></a>
<figcaption>Ubuntu package manifest</figcaption>
</figure>
<figure class="ms-shot" data-seq="8">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-008.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-008.webp" class="nozoom" width="1053" height="232" loading="lazy" decoding="async" alt="The physical storage adapters showed “Unknown” in this view. I checked the mounted datastores separately."></a>
<figcaption>Physical storage adapters</figcaption>
</figure>
<figure class="ms-shot" data-seq="10">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-010.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-010.webp" class="nozoom" width="818" height="236" loading="lazy" decoding="async" alt="NTP was running on the physical host before I started building the internal time service."></a>
<figcaption>Physical NTP status</figcaption>
</figure>
<figure class="ms-shot" data-seq="11">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-011.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-011.webp" class="nozoom" width="1079" height="203" loading="lazy" decoding="async" alt="The original VLAN 4095 trunk belonged to the connected switch. I left it in place."></a>
<figcaption>Original connected trunk</figcaption>
</figure>
<figure class="ms-shot" data-seq="12">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-012.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-012.webp" class="nozoom" width="569" height="210" loading="lazy" decoding="async" alt="Physical adapter list with vmnic0 at 1 Gbit/s and the other two adapters down."></a>
<figcaption>Physical adapter inventory</figcaption>
</figure>
<figure class="ms-shot" data-seq="22">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-022.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-022.webp" class="nozoom" width="1300" height="210" loading="lazy" decoding="async" alt="My offline check of the Ubuntu ISO found open-vm-tools in the full server image."></a>
<figcaption>Ubuntu ISO checks</figcaption>
</figure>
<figure class="ms-shot" data-seq="53">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-053.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-053.webp" class="nozoom" width="1300" height="502" loading="lazy" decoding="async" alt="The Windows transfer was still in progress. The destination read had yet to finish."></a>
<figcaption>Windows transfer in progress</figcaption>
</figure>
<figure class="ms-shot" data-seq="54">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-054.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-054.webp" class="nozoom" width="1300" height="502" loading="lazy" decoding="async" alt="Local verification report for the read-only Windows share and the copies on the Mac."></a>
<figcaption>All 135 transfers verified</figcaption>
</figure>
</div>
</details>

<details class="ms-roll"><summary>Planning the management domain (14)</summary>
<div class="ms-grid">
<figure class="ms-shot" data-seq="94">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-094.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-094.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="I chose VMware Cloud Foundation from the Installer’s product menu."></a>
<figcaption>Product selection</figcaption>
</figure>
<figure class="ms-shot" data-seq="95">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-095.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-095.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The wizard laid out the Plan, Prepare and Deploy stages."></a>
<figcaption>Installation stages</figcaption>
</figure>
<figure class="ms-shot" data-seq="98">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-098.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-098.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="I started a new VCF fleet inside the isolated network."></a>
<figcaption>New fleet</figcaption>
</figure>
<figure class="ms-shot" data-seq="99">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-099.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-099.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="I left existing components unchecked. The physical management stack stayed separate."></a>
<figcaption>Fresh components</figcaption>
</figure>
<figure class="ms-shot" data-seq="101">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-101.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-101.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The Automation option before I chose to defer it."></a>
<figcaption>Automation options</figcaption>
</figure>
<figure class="ms-shot" data-seq="102">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-102.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-102.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Installer planning screen with deployment of VCF Automation deferred."></a>
<figcaption>VCF Automation deferred</figcaption>
</figure>
<figure class="ms-shot" data-seq="103">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-103.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-103.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The wizard initially offered High Availability with Small sizing."></a>
<figcaption>Default sizing</figcaption>
</figure>
<figure class="ms-shot" data-seq="104">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-104.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-104.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="I kept Small and changed the deployment model to Simple."></a>
<figcaption>Simple and Small selected</figcaption>
</figure>
<figure class="ms-shot" data-seq="105">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-105.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-105.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The seven component allocations for Simple and Small in the planning wizard."></a>
<figcaption>Component resource allocations</figcaption>
</figure>
<figure class="ms-shot" data-seq="106">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-106.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-106.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The first network proposal, before I customized management traffic."></a>
<figcaption>Original network proposal</figcaption>
</figure>
<figure class="ms-shot" data-seq="107">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-107.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-107.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Full Stack VPC displayed the overlay and gateway options before I changed the selection."></a>
<figcaption>Full Stack VPC options</figcaption>
</figure>
<figure class="ms-shot" data-seq="109">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-109.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-109.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The initial ESA settings, before I tested the non-certified disk option."></a>
<figcaption>Original ESA options</figcaption>
</figure>
<figure class="ms-shot" data-seq="112">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-112.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-112.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The prerequisites also listed the infrastructure names and address pools I would need."></a>
<figcaption>Names and IP pools</figcaption>
</figure>
<figure class="ms-shot" data-seq="116">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-116.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-116.webp" class="nozoom" width="1300" height="648" loading="lazy" decoding="async" alt="My local summary of early placement and networking checks still includes the fourth host."></a>
<figcaption>Initial four-host checks</figcaption>
</figure>
</div>
</details>

<details class="ms-roll"><summary>Deployment and retries (17)</summary>
<div class="ms-grid">
<figure class="ms-shot" data-seq="127">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-127.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-127.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The Installer reports deployment in progress with zero milestones complete."></a>
<figcaption>Original deployment started</figcaption>
</figure>
<figure class="ms-shot" data-seq="128">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-128.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-128.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The first vCenter deployment tasks were running."></a>
<figcaption>First vCenter tasks</figcaption>
</figure>
<figure class="ms-shot" data-seq="129">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-129.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-129.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="Thirteen vCenter tasks had finished and the appliance deployment was still in progress."></a>
<figcaption>vCenter nearly complete</figcaption>
</figure>
<figure class="ms-shot" data-seq="130">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-130.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-130.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="All 14 vCenter tasks were complete when SDDC Manager started."></a>
<figcaption>SDDC Manager started</figcaption>
</figure>
<figure class="ms-shot" data-seq="131">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-131.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-131.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="SDDC Manager was configuring its repository."></a>
<figcaption>Repository configuration</figcaption>
</figure>
<figure class="ms-shot" data-seq="132">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-132.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-132.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The Installer shows vCenter and SDDC Manager complete and the vSphere cluster stage starting."></a>
<figcaption>vSphere cluster started</figcaption>
</figure>
<figure class="ms-shot" data-seq="133">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-133.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-133.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The failed task appeared before the progress banner changed."></a>
<figcaption>First failed task</figcaption>
</figure>
<figure class="ms-shot" data-seq="134">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-134.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-134.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The first failure was in Generate VCF Domain Runtime Data Model."></a>
<figcaption>Runtime model failure</figcaption>
</figure>
<figure class="ms-shot" data-seq="135">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-135.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-135.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The original job resumed with two milestones already complete."></a>
<figcaption>First retry accepted</figcaption>
</figure>
<figure class="ms-shot" data-seq="139">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-139.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-139.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="All 133 cluster tasks completed and NSX started."></a>
<figcaption>Cluster complete</figcaption>
</figure>
<figure class="ms-shot" data-seq="140">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-140.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-140.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="NSX service account configuration was in progress."></a>
<figcaption>NSX service account</figcaption>
</figure>
<figure class="ms-shot" data-seq="141">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-141.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-141.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The Installer was working on the NSX transport node collection."></a>
<figcaption>NSX transport nodes</figcaption>
</figure>
<figure class="ms-shot" data-seq="142">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-142.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-142.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The Installer shows all 91 NSX tasks complete and VCF Management Platform next."></a>
<figcaption>NSX complete</figcaption>
</figure>
<figure class="ms-shot" data-seq="145">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-145.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-145.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="VCF Management Services at two of 19 tasks with Telemetry in progress."></a>
<figcaption>Telemetry in progress</figcaption>
</figure>
<figure class="ms-shot" data-seq="150">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-150.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-150.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The diagnostic retry was accepted. Telemetry was waiting to start again."></a>
<figcaption>Diagnostic retry accepted</figcaption>
</figure>
<figure class="ms-shot" data-seq="151">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-151.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-151.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="The same Telemetry task failed after the name resolution check and restart."></a>
<figcaption>Telemetry failed again</figcaption>
</figure>
<figure class="ms-shot" data-seq="155">
<a href="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-155.webp"><img src="/homelab/can-codex-deploy-air-gapped-vcf-9-1-2-ms-a2/step-155.webp" class="nozoom" width="1600" height="914" loading="lazy" decoding="async" alt="After verifying the replacement certificate, I resumed the existing job."></a>
<figcaption>Retry after certificate repair</figcaption>
</figure>
</div>
</details>

## Would I let Codex build it again? {#verdict}

Absolutely. It went a lot smoother than I expected. I thought the part I’d enjoy most was watching the VMs come up. What stuck with me was asking why another retry would work. Codex came back with the saved specification and the live pool. I could see the difference in one field.

Next time I’d test the credential helper earlier and have Codex prove it could reconnect to an existing job before I walked away. I’d still make the calls on storage, network access and when to stop. It’s my only host.

## What we’re doing next {#next}

First I’ll investigate the CPU alarm, verify the deployed versions and check vSAN, vMotion, jumbo frames and NSX. The MS-A2 is licensed. I still need to license the nested domain through VCF Operations within 90 days using the [disconnected file exchange](/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/#disconnected).

Then I’ll verify compatibility and offline imports for Supervisor, Harbor and [vSphere Kubernetes Service (VKS)](/vcf/after-the-supervisor-vks-harbor-airgapped-vcf9/).

### Can I replace the pod and keep my data? {#workload-test}

Remember that 37-byte file? It held a random ID that made the round trip from my Mac mini to Ubuntu and back through [Guest Operations](#guest-operations).

This time I’ll pause Guest Operations and deploy an app from Ubuntu without my Mac sending files or running commands for me.

I’ll pick a Kubernetes worker that doesn’t have the app’s container image, watch it download the image from **Harbor**, my internal registry, and verify the build by its [digest](https://kubernetes.io/docs/concepts/containers/images/#image-names).

Kubernetes runs the app in a pod with a unique ID. On first startup, the app will save that ID on a [1 GiB persistent volume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/). From another VM, I’ll open the app at its private load balancer address and read the ID back.

Then I’ll have [Kubernetes replace the pod](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) and leave the volume in place.

I’ll check the new pod’s ID in Kubernetes, then refresh the same address in my browser. If the pod has **a new ID** and the page still shows **the original one**, I’ll know the data survived.
