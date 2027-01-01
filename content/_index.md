---
title: ""
description: "Devyn Harrington is a Practice Manager and VMware Cloud Foundation Architect at ClearBridge. Explore his VCF field notes, home lab builds, and leadership stories."
intro: |
  I’m a Practice Manager and VMware Cloud Foundation Architect at [ClearBridge](https://clearbridgetech.com/).

  I lead and mentor a team of consultants. Together, we design, deploy, and troubleshoot private clouds for federal agencies.

  I’m also a Marine Corps veteran, [Broadcom VCF Knight](https://expert.broadcom.com/partners/consulting-services/clearbridge-technology-group/knights/1053), and [VMware vExpert](https://vexpert.vmware.com/directory/15256).
explore:
  - title: VCF Field Notes
    url: /vcf/
    image: /images/vcf/vcf-9-1-upgrade/vcf-9-1-upgrade-hero-v2.png
    text: Architecture decisions, upgrade guides, and fixes from real deployments.
  - title: Home Lab
    url: /homelab/
    image: /images/vcf/vcf-9-1-home-lab/ryzen-homelab-banner.png
    text: Hardware, networking, and hands-on builds on my own equipment.
  - title: My Journey
    url: /journey/
    image: /images/journey/devyn-nidaros-cathedral-norway.jpg
    text: From the Marine Corps to consulting, leadership, and the road to a doctorate.
# Optional homepage excerpts. New articles fall back to their own metadata.
previews:
  /journey/one-class-at-a-time/:
    text: I went back to school hoping to finish my bachelor’s. Eight years and three degrees later, I’m starting a DBA.
    image: /images/journey/one-class-at-a-time.jpg
  /vcf/broadcom-vcf-knights-fy27-requirements/:
    text: What to finish before nomination, how VKS counts, and why May 1 matters for current Knights.
  /homelab/vcf-9-1-1-tepless-vks-nested-esxi-to-nginx/:
    text: How I got from three nested ESXi hosts to an NGINX deployment I could reach from my Mac.
    image: /images/home/nested-hosts.svg
---

<section class="home-recognition" aria-label="Broadcom recognition">
  {{< vanguard-banner >}}
  <a class="home-cert-link" href="/certifications/">View certifications <span class="home-arrow" aria-hidden="true"></span></a>
</section>

{{< explore-work >}}

<section class="home-section" aria-labelledby="home-latest">
  <h2 id="home-latest">Latest Articles</h2>
  {{< recent-articles limit="3" >}}
</section>

<section class="home-project" aria-labelledby="home-project-title">
  <img class="nozoom" src="/images/vcf/ms-a2-day-1/01-physical-lab-stack.jpeg" alt="My MINISFORUM MS-A2, switch, and power supply in the home lab rack" width="1152" height="1536" loading="lazy">
  <div>
    <p class="home-kicker">Featured Project</p>
    <h2 id="home-project-title">My single-node VCF home lab</h2>
    <p>I run three nested ESXi hosts on one MINISFORUM MS-A2. Follow the build from installing 128 GB of memory to deploying Kubernetes workloads.</p>
    <a class="home-text-link" href="/homelab/">Explore the full build series <span class="home-arrow" aria-hidden="true"></span></a>
  </div>
</section>
