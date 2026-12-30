+++
title = "How I Renewed My VMUG Advantage VCF 9 License and Assigned It to vCenter"
date = "2026-12-30"
draft = false
slug = "vmug-advantage-vcf-9-refresher-2-license-renewal"
author = "Devyn Harrington"
description = "How I used Refresher 2 to renew 128 VMUG Advantage cores, found the 2028 subscription and changed vCenter’s primary license in VCF Operations 9.1."
images = ["/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/00-featured-vcf-renewal.png"]
showHero = false
keywords = ["VMUG Advantage license renewal", "VMware Cloud Foundation 9.0 Refresher 2", "REV0-22.25", "VCF Operations 9.1", "VCF Business Services", "vCenter primary license", "disconnected licensing"]
tags = ["Home Lab", "VMware Cloud Foundation", "VCF Operations", "VCF 9.1", "Licensing", "VMUG Advantage", "vCenter", "ESX", "MINISFORUM MS-A2"]
categories = ["Home Lab"]
showDate = true
showReadingTime = true
showWordCount = false
showTableOfContents = true
technicalWalkthrough = true
+++

<link rel="stylesheet" href="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/renewal.css">
<script defer src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/figures.js"></script>

At the end of [my MS-A2 rebuild](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#refresher), I’d just licensed all 16 cores on my ESX host. VCF Operations showed **Fully Licensed** and **1 issue** on the same vCenter row.

My subscription was going to expire on **February 22, 2027**.

I figured I’d take my second VMUG Advantage refresher, request the renewal and watch that date change to 2028.

By noon the next day, I had **256 cores** in the VCF Business Services console. The 16 I was actually using still showed **February 22, 2027**.

So where did the 128 cores I’d just renewed end up?

## Where I left off on the MS-A2 {#starting-point}

I run [my nested VMware Cloud Foundation lab](/homelab/vcf-9-1-1-single-node-homelab/) on one MINISFORUM MS-A2. I rebuild the nested environment pretty often. This time I’d given the physical ESX 9.1.2 host its own vCenter, VCF Operations and a separate VCF License Server so I could tear down the nested lab without taking my licensing infrastructure with it.

On December 28, I’d [split 16 of my 128 cores](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#split) into `VCF-Physical` and left the other 112 in **Default**. The next morning I [registered the physical environment in Connected mode](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#register) and added that 16-core license to the server.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/01-registration.png" alt="VCF Operations shows the License Server and connection mode completed, a February 22 expiration for 16 cores and the prompt to start vCenter collection." caption="The February date was already in my first license file, before Operations had collected anything from vCenter." width="100%" height="auto" variant="technical" >}}

In **Operate → Administration → Integrations → Accounts**, I used **Start Collecting** on my vCenter account and clicked **Activate Management**. Then I [assigned `VCF-Physical` to vCenter](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#assign) in Operations. That took the host out of evaluation.

When I clicked **1 issue**, I could see exactly which subscription I needed to renew.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/02-warning.png" alt="The original split left 112 cores in Default and 16 in VCF-Physical. The issue names VCF-Physical and February 22, 2027." caption="Splitting off the 16 cores didn’t restart the subscription clock." width="100%" height="auto" variant="technical" >}}

## Getting a VMUG Advantage home lab license {#eligibility}

If you’re building your first lab, here’s how to qualify for a personal-use VCF license.

1. [Purchase a VMUG Advantage membership](https://vmug.com/advantage) and keep it active. Use the **same email address** for VMUG and your Broadcom certification account. If they differ, [VMUG Advantage support](mailto:advantage@vmug.com) can help you match them.
2. Choose an eligible VMware Certified Professional credential from [Broadcom’s certification catalog](https://www.broadcom.com/support/education/vmware/certification). [VMware’s program overview](https://blogs.vmware.com/cloud-foundation/2025/04/14/free-home-lab-licenses-for-vmware-certified-professionals/) lists the **VCP-VCF Administrator, Architect and Support** paths for VCF.
3. Once you pass and the certification posts, sign in to the [Broadcom Certification License Portal](https://support.broadcom.com/group/ecx/alpine-certificate) with that certification email. In your first year, go straight to [requesting the VCF license](#request). You won’t need a refresher yet.

The personal-use benefit covers **128 VCF cores** for learning and testing in your own lab. Keep it out of production and customer environments. My Administrator benefit also included [128 vDefend Core Units](https://blogs.vmware.com/security/2025/06/vdefend-part-of-vmug-advantage.html) and [12 Avi Service Units](https://blogs.vmware.com/load-balancing/2025/06/24/avi-load-balancer-is-now-part-of-vmug-advantage/). Those are separate products. Neither adds cores to the ESX pool.

### Which refresher do I need?

[VMware’s home lab license guide](https://blogs.vmware.com/code/2025/03/19/vmug-advantage-home-lab-license-guide/) lays out the renewal process in steps 10 and 11. The initial term covers a year. With an active Advantage membership, **Refresher 1** qualifies you for year two and **Refresher 2** for year three. The renewal window opens **60 days before expiration**.

I [earned my VCP-VCF](/vcf/my-certifications-journey-toward-broadcom-knights-eligibility/) on February 22, 2025. I’d already passed Refresher 1. Earning another certification along the way hadn’t reset my anniversary.

My Refresher 1 card said February 21, 2027. Business Services and Operations both said February 22. I used the earlier date to plan the renewal. On December 29, I was inside the window either way.

## Taking VMware Cloud Foundation 9.0 Refresher 2 {#exam}

The exam still had **9.0** in the name even though I’d just deployed 9.1.2. Here’s how I found it.

1. I had to email [VMUG Advantage support](mailto:advantage@vmug.com) to get my **refresher access code**.
2. On [Broadcom’s VMware certification page](https://www.broadcom.com/support/education/vmware/certification), I selected **Register for an exam** and signed in to [CertMetrics](https://cp.certmetrics.com/vmware/en/login).
3. I clicked **Schedule your exam**. That took me to [Pearson VUE](https://www.pearsonvue.com/us/en/broadcom.html), where I selected **Access Code** and entered the code from VMUG.
4. I selected **VMware Cloud Foundation 9.0 Refresher 2** and checked the exam number, `REV0-22.25`, before completing the order. From the order confirmation, I clicked **Begin Exam**.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/03-refresher.png" alt="Pearson VUE review for REV0-22.25, VMware Cloud Foundation 9.0 Refresher 2, with a 30-minute duration and the successful completion screen." caption="I passed Refresher 2 on December 29. I still had to request the renewed license." width="100%" height="auto" variant="technical" >}}

## Why I had nine license cards {#request}

I passed the exam on December 29. When I checked the [Certification License Portal](https://support.broadcom.com/group/ecx/alpine-certificate) the next morning, the Refresher 2 cards were there. I had three certification records across the page, each with a card for vDefend, Avi and VCF.

For ESX, look for **VCF-CLD-FND** and a quantity of **128** under your qualifying certification. Use the original award for your first request or the refresher you just passed for a renewal.

I’d requested vDefend first. For VCF, my **Refresher 2** card was at the bottom left. I clicked **Request License** and confirmed the request.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/04-request.png" alt="Nine Refresher 2 product cards with Request License buttons. The three VCF-CLD-FND cards show Pending after the request." caption="The three VCF cards represented one 128-core renewal in my account. I didn’t need to request VCF three times." width="100%" height="auto" variant="technical" >}}

By the time I was done, all nine cards showed **Pending**. Later that morning I received three fulfillment emails from Broadcom. At noon the cards **still** said Pending.

The link I needed was above the cards. I clicked **HERE** in **Version 9 licenses can be found HERE**. That opened the [VCF Business Services console](https://vcf.broadcom.com/), where the renewed cores were already available.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/05-fulfillment.png" alt="Broadcom’s fulfillment notification, the Version 9 link above the certification cards and a VCF card still marked Pending." caption="The email arrived at 10:01 a.m. Eastern. At noon the portal still showed Pending." width="100%" height="auto" variant="technical" >}}

## Where the extra 128 cores went {#subscriptions}

In **Licensing → Licenses → Version 9+**, I expected to see the same two allocations with a new expiration date. Instead, `VCF-Physical` still had 16 cores and **Default had gone from 112 to 240**.

I clicked the name of each license and scrolled down to **Subscriptions**. That’s where the numbers started to make sense. An **allocation** tells me how many cores I’ve set aside. The **subscriptions** behind it tell me how long I can use those cores. In Default, there were two rows, each with its own **Quantity**, **End Date** and **Status**.

| Allocation | Feb 22, 2027 | Feb 22, 2028 | Total |
| :--- | ---: | ---: | ---: |
| VCF-Physical | 16 | 0 | 16 |
| Default | 112 | 128 | 240 |
| **VCF cores** | **128** | **128** | **256** |

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/06-two-terms.png" alt="Subscriptions shows 16 cores ending in 2027 on VCF-Physical. Default combines 112 ending in 2027 with 128 ending in 2028. License History shows a system increase of 128." caption="License History on Default showed the system changing the quantity from 112 to 240. My existing split hadn’t changed at all." width="100%" height="auto" variant="technical" >}}

The two terms overlapped. That explained the 256. I still had a 128-core annual benefit, and I needed 16 cores from the subscription ending in **2028**. I left the separate vSAN line alone. That one’s measured in TiB.

## Getting 16 cores from the right subscription {#split}

My first thought was to [change the capacity](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/manage-licenses-in-the-vcf-business-services-console/edit-license-capacity.html) of `VCF-Physical`. If I added 16 cores, which subscription would they come from?

On the old license I opened **Actions → Change Capacity**. The form let me enter a new quantity, but I couldn’t select a subscription. I changed the capacity from **16 to 32**, reviewed the summary and clicked **Finish**.

Default dropped from **240 to 224**. I went right back to **Subscriptions** on `VCF-Physical`. All 32 cores still expired on February 22, 2027.

That told me how many cores from the original term were left in Default.

**128 original cores − 32 in VCF-Physical = 96.**

My plan was to set those 96 cores aside so I could pull 16 from the renewed subscription. The increase to 32 was a test in my lab. My MS-A2 still only needed 16 cores. If you’re following along, start with the quantities in your own **Subscriptions** rows. You can skip my test.

1. Back under **Licenses → Version 9+**, I opened **Manage Licenses (Split/Merge)**, selected **VMware Cloud Foundation (cores)** and chose [Create Split License](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/manage-licenses-in-the-vcf-business-services-console/split-licenses.html).
2. I named the split `VCF-Expiring-2027` and set **New Capacity** to **96**. I clicked **Next**, checked that Default would go from 224 to 128, then clicked **Finish**.
3. I repeated the process with **16** cores and named the new split `VCF-Physical-2028`. That left **112** in Default.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/07-split.png" alt="The test leaves all 32 allocated cores on the 2027 term. The next summaries show 96 cores set aside, then 16 split off for the replacement." caption="Panel A shows the size of the old allocation. The host was still consuming just 16 cores." width="100%" height="auto" variant="technical" >}}

Here’s where all 256 cores were after those changes.

| License | Cores | What I used it for |
| :--- | ---: | :--- |
| VCF-Physical | 32 | Original physical allocation |
| VCF-Expiring-2027 | 96 | Set aside during the split |
| VCF-Physical-2028 | 16 | Replacement for the MS-A2 |
| Default | 112 | Reserved for future nested builds |

I can name a license anything I want. Before I touched the working assignment, I opened `VCF-Physical-2028` and checked **Subscriptions** again. One row, **Active**, **16 cores**, **February 22, 2028**. That was the proof I needed.

The 96 and 112 in the table are the balances I saw. I haven’t verified the final subscription dates for those two pools. Don’t assume the console always pulls from the oldest subscription first. If your split shows a mix of dates, check how many cores each row contributes before you move anything.

On paper, **112 cores would cover seven more hosts at 16 licensed cores each**. Before I [build the nested hosts](/homelab/vcf-9-1-1-tepless-vks-nested-esxi-to-nginx/), I still have to check how much CPU, RAM and storage the MS-A2 can give them. [William Lam’s example](https://williamlam.com/2025/11/quick-tip-configure-nested-esx-cores-per-cpu-for-optimal-licensing.html) shows why I also check the virtual socket layout. Two nested hosts with the same vCPU count can consume very different amounts of licensed capacity.

## Adding the new license to the existing License Server {#server}

I wanted to see the replacement in VCF Operations before giving up the license my host was using. I kept `VCF-Physical` attached and [added the new split to the same server](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/add-a-license-to-vcf-operations.html).

In Business Services, I went back to **Licensing → Licenses → Version 9+ → Add to VCF Operations**. I checked **only** `VCF-Physical-2028` and clicked **Next**.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/08-verify.png" alt="One active subscription supplies 16 cores through February 22, 2028. Only VCF-Physical-2028 is checked in Add to VCF Operations." caption="The top row is the subscription I verified. The checked row below is the allocation I added." width="100%" height="auto" variant="technical" >}}

1. Under **Choose a VCF Operations**, I selected my existing physical registration in **Connected** mode and clicked **Next**.
2. Under **Choose a License Server**, I selected the server that already listed `VCF-Physical` and clicked **Save and Next**.
3. On **Summary**, I checked for both licenses on that one server, then clicked **Next → Finish**.

<figure class="renewal-pool">
  <figcaption>One License Server, two allocations</figcaption>
  <div class="renewal-capacity"><span>VCF-Physical <b>32 cores</b></span><span>VCF-Physical-2028 <b>16 cores</b></span></div>
  <div class="renewal-used"><strong>16 of 48 cores in use</strong> by one physical host</div>
</figure>

That total would look exactly the same before and after I switched vCenter. To confirm which license was in use, I needed to check the individual rows.

### Updating the local license file

Back in **VCF Operations → Manage → Licensing → Licenses & Registration → Version 9+**, I clicked **Update Licenses**. The download listed both allocations.

The new 16-core license said **June 27, 2027**. I’d just checked February 22, 2028. Where did June come from?

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/09-update.png" alt="Business Services directs me to Update Licenses in Operations. The downloaded file lists February 22, 2027 for 32 cores and June 27, 2027 for 16 cores." caption="The download showed the validity of the local file. I went back to the subscription details to check the full term." width="100%" height="auto" variant="technical" >}}

I was looking at three different fields.

- **Expiration Date** in the downloaded file was **June 27, 2027** for the replacement. That was how far the local file covered those 16 cores at the time.
- **Next Usage Report Due** in Operations also said **June 27, 2027**. VCF 9.1 requires [usage reporting and a license update](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/update-licenses.html) at least every 180 days, even with time left on a subscription.
- **End Date** under **Business Services → Licenses → VCF-Physical-2028 → Subscriptions** was **February 22, 2028**. That’s the term I’d renewed.

The local file can expire before the subscription does. I use the earliest applicable deadline I see to plan the next exchange, and check the dates again after it completes.

## Changing the primary license on vCenter {#assign}

Updating the file made the new license available. My **vCenter Systems** row still showed `VCF-Physical`.

On that same **Version 9+** page in Operations, I scrolled down to **vCenter Systems** and [changed the primary license](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/assign-a-licenses-to-a-vcenter-instance.html).

1. I checked the box beside the vCenter that manages the physical MS-A2.
2. I clicked **Assign Primary License**, selected `VCF-Physical-2028` and clicked **Assign**.
3. I went back to **vCenter Systems** and checked the name under **Primary Licenses**.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/10-assign.png" alt="Assign Primary License button, radio button for VCF-Physical-2028 and the vCenter row showing the replacement with 16 cores used and zero unlicensed." caption="The button in the first panel stays grayed out until you select the vCenter row. The last panel confirms which license took effect." width="100%" height="auto" variant="technical" >}}

The row now showed **VCF-Physical-2028**, **Fully Licensed = Yes** and **0 issues**. Operations counted **one licensed ESX host, 16 licensed cores and zero unlicensed cores**.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/11-primary.png" alt="The asset chart shows all 16 cores licensed. vCenter has zero issues. Local usage is zero on VCF-Physical and 16 on VCF-Physical-2028." caption="The old allocation still had an expiration warning of its own. It was no longer the primary license on vCenter." width="100%" height="auto" variant="technical" >}}

At this point, I thought all I had left to do was remove the old license from the License Server.

## Why Business Services wouldn’t let me remove the old license {#usage}

In Business Services, I opened the **⋮** menu on `VCF-Physical` and chose **Remove License from License Server**. I got this message.

> You cannot remove the license from the license server because the license is assigned to vCenter systems.

I’d just confirmed that vCenter was using the new license. I put the two screens side by side.

| December 30, 2026 (Eastern) | VCF-Physical | VCF-Physical-2028 |
| :--- | ---: | ---: |
| Operations, 12:37 p.m. | 0 of 32 | 16 of 16 |
| Business Services, 1 p.m. | 16 of 32 | 0 of 16 |

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/12-mismatch.png" alt="VCF Operations shows all 16 cores on the 2028 license. Business Services still shows all 16 on the original license." caption="Both screens agreed on how many cores I was using. They disagreed on which license was supplying them." width="100%" height="auto" variant="technical" >}}

The error asked me to update usage and try again. I checked **Licensing → VCF Operations Registrations → my physical registration → Usage Files Upload History** in Business Services. In Operations, I went back to **Licenses & Registration → Manage → Files History**. The tab that opened was labeled **File History**.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/13-blocked.png" alt="The old license menu offers Remove License from License Server. The error asks for new usage data. In Operations, Manage contains Files History." caption="I chose Remove License from License Server on the old allocation. I left Delete and the registration itself alone." width="100%" height="auto" variant="technical" >}}

Another confirmed exchange appeared in Operations. A second removal attempt at 1 p.m. returned the same error. Before trying anything else, I wanted to know what was actually in the report.

### What the readable report showed

On the latest confirmed row in **File History**, I clicked the download icon under **Usage File** on the left and selected **Download as .rpt**. The **License File** on the right is what comes back from Business Services.

The report was generated at **12:57 p.m. Eastern on December 30**, about 20 minutes after I switched vCenter. I matched the license IDs privately against the two allocations.

The current vCenter summary showed **one ESX host consuming 16 cores on the replacement**. The old license was listed under `unassigned_licenses`. So far, that matched Operations.

Then I checked the time periods inside the report. All three embedded usage records were from **December 29**, before I’d changed anything.

<details>
<summary>Which fields and time periods I compared in VCF Operations 9.1.2</summary>

In `usage_data.vcenters`, I checked `aggregated_esx_license_consumption` and confirmed `esx_licensed_from_this_ops` was true. [Broadcom’s field reference](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/update-licenses.html) lists those fields for 9.1.2 and later. I compared that summary with the records in `jws_child_asset_usages`.

| December 29, Eastern | License | Cores |
| :--- | :--- | ---: |
| 8:00 to 8:54 a.m. | VCF-Physical | 16 |
| 8:00 to 8:53 a.m. | VCF-Physical | 16 |
| 7:00 to 7:24 p.m. | VCF-Physical | 16 |

The first two windows overlap. All three describe the same host. Adding those rows together would turn a 16-core lab into 48 cores on paper. The evening record also crossed into December 30 in UTC, so I compared everything in Eastern time.

I kept the files local. If you’re checking your own report, keep license IDs, environment details and signed data out of public tools and screenshots.

</details>

A file created after a change can still contain usage from before it. That gave me something specific to look for in the next exchange. I can’t tell from the report which record Business Services used to block removal or when the portal will catch up.

## Connected and disconnected licensing in VCF 9.1 {#reporting}

My physical lab is **Connected**. The next nested deployment I’m planning will be air-gapped, so I wanted to know which files I’d need to move myself.

{{< lab-product-image src="/homelab/vmug-advantage-vcf-9-refresher-2-license-renewal/images/14-reporting.png" alt="Connected and Disconnected registration options and the Usage File download menu with .rpt and .gzip choices." caption="I used the readable .rpt to investigate. The signed .gzip is the usage file Business Services accepts." width="100%" height="auto" variant="technical" >}}

| Task | Connected (automatic) | Disconnected |
| :--- | :--- | :--- |
| Usage | Operations sends it daily. | Transfer and upload the signed `.gzip`. |
| License file | Operations downloads and applies it. | Download the file and import it into Operations. |
| Verify | Check File History and the last report date. | Confirm the import and next due date. |

With [automated updates in Connected mode](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/update-licenses/updatelicenses.html), Operations handles the file exchange every 24 hours by default. I used **Update Licenses** to pick up my change immediately. If you’ve configured **Manual** license updates in Connected mode, usage still goes out daily, but you’re responsible for applying the license update at least every 180 days.

That daily schedule doesn’t tell me when Business Services will change a consumption row. [Broadcom’s upload reference](https://developer.broadcom.com/xapis/vcf-business-services-console-apis/latest/vcf/license-usage/api/v1/tenants/tenant_id/license-usage/upload/post/) distinguishes a successful upload from processing. Submitting the same file again can return a duplicate-upload error.

### How I’d exchange files in an air-gapped lab {#disconnected}

For an **already registered** disconnected instance, I’d follow [Broadcom’s VCF 9.1 procedure](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/update-licenses/update-licenses-in-disconnected-mode.html) at least every **180 days** and ahead of any earlier deadline shown in Operations. I’d also do it after a licensing change.

1. **Generate the usage file inside the lab.** After an assignment change, [Broadcom KB 452390](https://knowledge.broadcom.com/external/article/452390/license-used-capacity-does-not-reflect-t.html) recommends waiting at least 15 minutes before exporting. In Operations, go to **Manage → Licensing → Licenses & Registration → Generate Usage File**. Save the fresh signed `.gzip`.
2. **Move the usage file out.** Use the approved transfer process for your environment to move that file unchanged to a connected workstation. Keep the readable `.rpt` for troubleshooting. Recompressing it won’t produce the signed submission.
3. **Upload it against the correct registration.** In Business Services, open **Licensing → VCF Operations Registrations** and click the instance that generated the file. Choose **Actions → Upload Usage File**, select the file and click **Upload and Next**.
4. **Bring the license file back.** Click **Download**, save the resulting license file and click **Finish**. Transfer that file back into the disconnected environment.
5. **Import and verify.** In Operations, return to **Licenses & Registration**. On the **Registration and License Server Status** card, click **Manage → Registration Details → Import License File**. Choose **Browse → Import → Complete**. Check the confirmation, next reporting deadline and the primary license on the intended vCenter.

One detail I’d put in the maintenance checklist for a disconnected site is to verify **both directions**. Business Services can generate a license file before usage is due without a new report. Being able to download a file doesn’t prove the outbound report was submitted.

## Links I’d keep handy {#references}

- **Getting licensed** · [VMUG Advantage](https://vmug.com/advantage) · [Home lab license guide](https://blogs.vmware.com/code/2025/03/19/vmug-advantage-home-lab-license-guide/) · [Pearson VUE exam support](https://www.pearsonvue.com/us/en/broadcom.html)
- **Requesting and allocating cores** · [Certification License Portal](https://support.broadcom.com/group/ecx/alpine-certificate) · [VCF Business Services](https://vcf.broadcom.com/) · [Splitting a license](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/manage-licenses-in-the-vcf-business-services-console/split-licenses.html)
- **Reporting and cleanup** · [Connected updates](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/update-licenses/updatelicenses.html) · [Disconnected file exchange](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/update-licenses/update-licenses-in-disconnected-mode.html) · [Removing a license from a License Server](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/manage-licenses-in-the-vcf-business-services-console/remove-a-license-from-vcf-operations.html)

## What’s still open as of December 30, 2026 {#cleanup}

The MS-A2 is fully licensed on the subscription ending **February 22, 2028**. When I checked **Used Capacity** in Business Services again, it still showed **16 of 32 cores** on `VCF-Physical` and **0 of 16** on `VCF-Physical-2028`. Operations already showed all 16 cores on the new license.

Both attempts to remove the old license were blocked, so I’m leaving it attached to the License Server while Connected reporting runs. Here’s what I’ll check next.

1. Compare the next confirmed exchange with **Usage Files Upload History**. Look for consumption recorded **after** the reassignment.
2. Verify that Business Services shows **0/32** on `VCF-Physical` and **16/16** on `VCF-Physical-2028`, and that no other vCenter uses the old split.
3. Retry **Remove License from License Server** on `VCF-Physical` only. If it succeeds, click **Update Licenses** in Operations and recheck the primary license, one host, 16 licensed cores, zero unlicensed cores, zero vCenter issues and the next reporting deadline.

If removal is still blocked after a fresh exchange covers the switch, I’ll keep both allocations attached and [follow up with Broadcom](https://support.broadcom.com/web/ecx/software-contact-support).

<!-- Add a dated outcome and sanitized confirmation images here after verifying the result. -->

When I finished [the last article](/homelab/ms-a2-esx-nvme-recovery-vcf-licensing/#refresher), I wanted to know if my 16/112 split would carry forward. The original 16 kept their February 2027 date. All 128 renewed cores went into Default alongside the other 112.

If you’re coming up on your own renewal, check **Subscriptions** on the license vCenter is using before you make a change. Then check it again on the replacement. In my lab, those two rows told me more than the 256-core total ever could.
