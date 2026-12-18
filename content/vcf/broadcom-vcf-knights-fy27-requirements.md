+++
title = "What Changed for Broadcom VCF Knights in FY27?"
date = "2026-12-18"
draft = false
description = "How VKS counts, which two VCF specializations to choose, what to finish before nomination, and why May 1 matters if you’re already a Knight."
images = ["/images/vcf/broadcom-vcf-knights-fy27-requirements.png"]
featureimage = "images/vcf/broadcom-vcf-knights-fy27-requirements.png"
hideFeatureImage = true
tags = ["Broadcom Knights", "VMware Cloud Foundation", "VCF", "VKS", "VCAP", "Certification"]
categories = ["VCF"]
showDate = true
showReadingTime = true
showWordCount = false
showTableOfContents = false
showHero = false
+++

{{< article-cover src="images/vcf/broadcom-vcf-knights-fy27-requirements.png" alt="Broadcom VCF Knights FY27 Requirements. A knight looks out over a mountain path toward a sunlit citadel." >}}

On July 31, 2026, I earned my first two Broadcom Knight badges, one for VCF Networking and one for vSphere Kubernetes Service (VKS).

If I’d stopped there, I’d still be **one specialization short** under the new FY27 requirements.

<div class="credential-grid">
{{< credential-card title="VCF Networking" issuer="Broadcom" category="Broadcom Knight" image="/images/badges/broadcom-knight-vcf-networking.png" url="https://www.credly.com/badges/80a6a78b-827a-4aee-8761-367baf66fd90/public_url" issued="July 31, 2026" >}}
{{< credential-card title="vSphere Kubernetes Service" issuer="Broadcom" category="Broadcom Knight" image="/images/badges/broadcom-knight-vsphere-kubernetes-service.png" url="https://www.credly.com/badges/3c3873ec-2821-4e60-bd5b-bc584cf1f581/public_url" issued="July 31, 2026" >}}
</div>

Earlier this year, I wrote about [my path to becoming a Broadcom Knight](/vcf/my-certifications-journey-toward-broadcom-knights-eligibility/). If you’re using that post to plan your own path, here’s where things have changed for VMware Cloud Foundation (VCF).

Already a Knight? [Check the February and May deadlines](#already-a-knight-check-two-dates) before you go by the expiration date on your badge.

## Where VKS fits now

In FY26, you needed at least one VCF specialization, and VKS was an option. In FY27, you need **two different specializations** from Networking, Storage, Operations and Automation. Everyone on the standard VCF path also needs to pass the [VKS VCAP exam](https://www.broadcom.com/support/education/vmware/certification/VKS-9.0) (3V0-24.25).

**VKS is a separate exam requirement.** A previous pass counts and you keep your VKS badge. You don’t need a VKS customer deployment to satisfy this requirement, and VKS can’t be one of your two specializations.

In my case, I added [Automation in August, Storage in October and Operations in November](/certifications/). Networking and Automation, for example, give me the pair I need.

## How I’d plan the exams

For one platform role, plan on **one VMware Certified Professional (VCP) exam and four VMware Certified Advanced Professional (VCAP) exams**. Say you’re an Implementation consultant working in Networking and Operations. You’d take the Administrator exams for the platform, and your list would look like this.

| Area | Exam |
| --- | --- |
| VCF Administrator | VCP 2V0-17.25 |
| VCF Administrator | VCAP 3V0-11.26 |
| VKS | VCAP 3V0-24.25 |
| Networking | VCAP 3V0-25.25 |
| Operations | VCAP 3V0-22.25 |

The change to watch here is the [role-specific platform VCAP](https://blogs.vmware.com/cloud-foundation/2026/08/31/elevate-your-enterprise-value-with-new-vcap-and-vcdx-certifications/). It needs to match your platform VCP. If you’re pursuing Architecture, use the Architect pair. The Support Knight path is for eligible Distribution Support partners. Check [Broadcom’s exam catalog](https://www.broadcom.com/support/education/vmware/certification) before scheduling.

There’s also annual anti-bribery training with a built-in assessment. In the VCF 9.x sales track, pass the VSP Sales Assessment for Proven Professional (PP) and the Sales Simulation for Certified Expert (CE).

## Which two specializations would I pick?

As a practice manager, I’d start by asking you to walk me through your last two VCF projects. What did you personally design or implement? What did you hand over to the customer?

On the networking side, I’d pull out the NSX Tier-0 design, the uplink configuration and the test results showing traffic could reach the upstream network. That tells a reviewer a lot more than “I deployed NSX.”

You need PP and CE for your platform role and each of your two specializations. Specialization PP can be earned through evidence or a capability attestation. The matching VCAP applies to CE, along with proof of field experience.

That’s **three technical CE submissions**. For Architecture or Implementation, each one needs two VCF 9.x customer engagements from the past 24 months, with statements of work and the designs or implementation documents you delivered. Support candidates document at least 100 cases per area.

If you work in a restricted environment, ask your sponsor about an authorized expert review and attestation. Keep customer documents in approved channels.

## Get the lab reviewed before nomination

[Knights](https://www.broadcom.com/how-to-buy/software-partners/work-with-partners/knights) is an invitation-only partner program. New candidates can pursue it year-round under the FY27 requirements that took effect November 1, 2026. Talk to your sponsor early. The certifications and Solution Lab validation need to be complete **before formal nomination**.

For Architecture and Implementation, you’ll demonstrate three of nine use cases to your sponsor in a permanent VCF lab. A shared or nested lab can qualify. A temporary VMware Hands-on Lab won’t meet that requirement. A current FY26 lab validation carries forward.

For a self-service demo, I’d start with a question an application team might ask. “Can we get a test cluster without putting in a ticket every time?” I’d walk my sponsor through the request, the Kubernetes cluster coming online and the team deploying its first workload.

## Already a Knight? Check two dates

Once you’re accepted, document at least one business outcome per quarter and review it with your sponsor along with your program participation. For those of us carrying over from FY26, these are the first two dates I’d put on the calendar.

- **February 1, 2027** — Get sponsor sign-off for Q1, covering November 1 through January 31.
- **May 1, 2027** — Get Q2 sign-off and meet the FY27 requirements, including current credentials. Even if your Knight badge was extended to November 15, 2027, the May deadline still applies.

Membership renews annually. If you miss the May compliance deadline, your Knight status lapses and you can reapply starting November 1, 2027. Check the separate two-year PP and CE expiration dates in [CertMetrics](https://cp.certmetrics.com/vmware/en/credentials/status). A CE earned in February 2025 could come due in February 2027, well before the May review.

## What I’d report to my sponsor

Take that self-service demo. If it turned into a real deployment, I’d call the application team a few weeks later and ask how they got their last test cluster. A useful quarterly update might sound like this.

> After our workshop, two application teams provisioned their own test clusters and deployed their first workloads without opening infrastructure tickets.

I’d leave the customer’s name and environment details out of it. What I’d want my sponsor to know is that the team used to wait on a ticket. Now they can get to work on their own.

---

*This is my take on Broadcom’s December 2026 FY27 VCF Knights briefing. For the latest requirements for your role, check the [Broadcom Partner Portal](https://partnerportal.broadcom.com/) and confirm your plan with your sponsor.*
