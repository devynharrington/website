#!/usr/bin/env python3
"""Single-host vCenter 9.1 lab example. Preview by default. Use --apply to enroll.
Written for the MS-A2 recovery walkthrough, independently of the private script.
SDK: https://github.com/vmware/pyvmomi (tested with pyvmomi 9.1.2.0 and mocks)
API: https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/
"""
import argparse
import hashlib
import ssl
import sys
from getpass import getpass
from pathlib import Path

from pyVim.connect import Disconnect, SmartConnect
from pyVim.task import WaitForTask
from pyVmomi import vim, vmodl

# Edit this block. Use DNS names, not URLs. Never put passwords in this file.
VCENTER = "vc01.example.test"
ESX = "esx01.example.test"
SSO_USER = "administrator@vsphere.local"
CA_FILE = Path.home() / "Downloads" / "vmca.cer"
VMCA_SHA256 = ""  # VMCA root from the trusted vCenter appliance console
ESX_SHA256 = ""   # Host certificate from the trusted ESX console

DATACENTER = "DC-Physical"
CLUSTER = "CL-Physical"
FOLDERS = ("01-Management", "02-Connected-Staging",
           "03-AirGap-Infrastructure", "04-Nested-VCF")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(der, fingerprint, label):
    expected = fingerprint.strip().replace(":", "").lower()
    check(expected and hashlib.sha256(der).hexdigest() == expected,
          f"Check the {label} SHA-256 fingerprint against the trusted console.")


def vcenter_context():
    data = CA_FILE.read_bytes()
    if data.startswith(b"-----BEGIN CERTIFICATE-----"):
        data = ssl.PEM_cert_to_DER_cert(data.decode("ascii").strip())
    verify(data, VMCA_SHA256, "VMCA root")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cadata=data)
    return context


def host_certificate():
    # Read the public certificate only. Trust it only after the console match.
    pem = ssl.get_server_certificate((ESX, 443), timeout=10)
    verify(ssl.PEM_cert_to_DER_cert(pem), ESX_SHA256, "ESX host")
    return pem


def single(items, kind, name):
    if not items:
        return None
    check(len(items) == 1 and isinstance(items[0], kind) and items[0].name == name,
          f"Expected only {name} here. Review the inventory in vSphere.")
    return items[0]


def check_cluster(cluster):
    cfg = cluster.configurationEx
    check(getattr(cfg.dasConfig, "enabled", None) is False
          and getattr(cfg.drsConfig, "enabled", None) is False
          and getattr(cfg.vsanConfigInfo, "enabled", False) is False,
          "Check HA, DRS and vSAN in vSphere before continuing.")


def inventory(root, apply):
    dc = single(root.childEntity, vim.Datacenter, DATACENTER)
    cluster = single(dc.hostFolder.childEntity, vim.ClusterComputeResource, CLUSTER) if dc else None
    host = None
    if cluster:
        check_cluster(cluster)
        host = single(cluster.host, vim.HostSystem, ESX)
        if host:
            check(host.runtime.connectionState == "connected",
                  "The existing host is disconnected. Inspect it in vSphere.")

    children = {obj.name: obj for obj in dc.vmFolder.childEntity} if dc else {}
    missing = []
    for name in FOLDERS:
        if name in children:
            check(isinstance(children[name], vim.Folder), f"VM name conflict: {name}")
        else:
            missing.append(name)

    if not dc:
        print("Create datacenter", DATACENTER)
    if not cluster:
        print("Create cluster", CLUSTER)
    for name in missing:
        print("Create VM folder", name)
    if not host:
        cert = host_certificate()
        print("Add", ESX, "to", CLUSTER, "(host certificate verified)")
    elif not missing:
        print("Inventory already matches. Host connected.")
        return
    if not apply:
        print("Preview only. No inventory changes or host login.")
        return

    if not host:
        password = getpass(f"ESX root password for {ESX}: ")
        check(password, "ESX password required.")
        spec = vim.host.ConnectSpec(hostName=ESX, userName="root", password=password,
                                    sslCertificate=cert, force=False)
    if not dc:
        dc = root.CreateDatacenter(DATACENTER)
    if not cluster:
        # The MS-A2 run used the default specification. Check before adding the host.
        cluster = dc.hostFolder.CreateClusterEx(CLUSTER, vim.cluster.ConfigSpecEx())
        check_cluster(cluster)
    for name in missing:
        dc.vmFolder.CreateFolder(name)
    if not host:
        WaitForTask(cluster.AddHost_Task(spec, True))

    host = single(cluster.host, vim.HostSystem, ESX)
    check(host and host.runtime.connectionState == "connected",
          "Check host connection state and Recent Tasks in vSphere.")
    found = {obj.name for obj in dc.vmFolder.childEntity if isinstance(obj, vim.Folder)}
    check(set(FOLDERS) <= found, "Check the VM folders in vSphere.")
    print(ESX, "connected in", f"{DATACENTER}/host/{CLUSTER}")
    print("VM folders:", ", ".join(FOLDERS))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--apply", action="store_true", help="Create missing items and add the host")
    args = parser.parse_args()
    for name in (VCENTER, ESX):
        check("." in name and not name.lower().endswith(".example.test")
              and not any(ch in name for ch in "/:@ "), "Set both lab DNS names first.")
    check(VCENTER.lower() != ESX.lower(), "Use separate vCenter and ESX names.")
    check(FOLDERS and len(set(FOLDERS)) == len(FOLDERS), "Use unique folder names.")
    check(sys.stdin.isatty(), "Run in an interactive terminal for password prompts.")
    context = vcenter_context()
    print("APPLY" if args.apply else "PREVIEW", VCENTER, "with host", ESX)
    session = SmartConnect(host=VCENTER, user=SSO_USER, sslContext=context,
                           pwd=getpass(f"vCenter password for {SSO_USER}: "))
    try:
        inventory(session.content.rootFolder, args.apply)
    finally:
        Disconnect(session)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, vmodl.MethodFault) as error:
        print("Stopped:", getattr(error, "msg", None) or str(error), file=sys.stderr)
        sys.exit("Check settings and Recent Tasks. Preview again before retrying.")
