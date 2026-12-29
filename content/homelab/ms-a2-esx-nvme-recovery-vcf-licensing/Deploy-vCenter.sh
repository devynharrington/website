#!/bin/bash
# New vCenter on a standalone ESX host. Based on my macOS VCSA 9.1.2 lab deployment.
# Usage: bash Deploy-vCenter.sh [preview|precheck|deploy]
set -eu
umask 077

# Edit these examples to match your own lab. Do not put passwords here.
iso="/Volumes/VMware VCSA"
esx_name="esx01.example.test"
esx_ip="192.0.2.10"
vc_name="vc01.example.test"
vc_ip="192.0.2.20"
prefix="24"
gateway="192.0.2.1"
dns="192.0.2.53"
ntp="ntp.example.test"
vm_name="vc01"
datastore="datastore1"
port_group="VM Network"
sso_domain="vsphere.local"

esx_name=${esx_name%.}
vc_name=${vc_name%.}
stop() { echo "$*" >&2; exit 1; }
mode=${1:-preview}
case "$mode" in
  preview|precheck|deploy) ;;
  *) stop "Usage: bash Deploy-vCenter.sh [preview|precheck|deploy]" ;;
esac
base="$iso/vcsa-cli-installer"
cli="$base/mac/vcsa-deploy"
template="$base/templates/install/embedded_vCSA_on_ESXi.json"
[[ -r "$template" ]] || stop "Mount the VCSA ISO and check the template path: $template"
python3 --version >/dev/null 2>&1 || stop "Install Python 3 first."
work=$(mktemp -d "$HOME/vcsa-$mode.XXXXXXXX")
file="$work/vcsa.json"
echo "Private configuration and logs: $work"

python3 - "$template" "$file" "$esx_ip" "$vm_name" "$datastore" "$port_group" \
  "$vc_name" "$vc_ip" "$prefix" "$gateway" "$dns" "$ntp" "$sso_domain" <<'PY'
import json, sys
from ipaddress import IPv4Address, IPv4Interface
from pathlib import Path

(src, dest, host, vm, store, network, name, ip, prefix, gw, dns, ntp, domain) = sys.argv[1:]
data = json.loads(Path(src).read_text(encoding="utf-8-sig"))
v = data["new_vcsa"]
if data.get("__version") != "2.13.0" or "ip_family" not in v["network"]:
    sys.exit("Expected the VCSA 9.1.2 standalone ESXi template (2.13.0). Check your ISO.")
subnet = IPv4Interface(ip + "/" + prefix).network
if IPv4Address(gw) not in subnet or IPv4Address(host) == IPv4Address(ip):
    sys.exit("Check the gateway, prefix and separate ESX and vCenter IP addresses.")
IPv4Address(dns)
# Blank passwords tell the installer to prompt interactively.
v["esxi"].update(hostname=host, username="root", password="",
                 deployment_network=network, datastore=store)
v["appliance"].update(name=vm, deployment_option="tiny", thin_disk_mode=True)
v["network"].update(ip_family="ipv4", mode="static", system_name=name,
                    ip=ip, prefix=prefix, gateway=gw, dns_servers=[dns])
v["os"].pop("time_tools_sync", None)
v["os"].update(password="", ssh_enable=False, ntp_servers=ntp)
v["sso"].update(password="", domain_name=domain)
data["ceip"]["settings"]["ceip_enabled"] = False
Path(dest).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY

echo "New VM: $vm_name ($vc_name, $vc_ip/$prefix) on $esx_name ($esx_ip)"
echo "Target: $datastore | $port_group | Tiny, thin | SSO: $sso_domain"
if [[ "$mode" == preview ]]; then
  echo "Preview only. Review $file. Edit this script's settings for the next run."
  exit 0
fi

case "$esx_name $vc_name $ntp $esx_ip $vc_ip $gateway $dns" in
  *example.test*|*192.0.2.*) stop "Replace all example names and addresses first." ;;
esac
[[ -x "$cli" ]] || stop "Check the installer at $cli"
command -v dig >/dev/null || stop "This helper requires dig."
check_dns() {
  local fqdn="$1" ip="$2" forward reverse
  forward=$(dig +short +time=3 +tries=1 "@$dns" "$fqdn." A)
  reverse=$(dig +short +time=3 +tries=1 "@$dns" -x "$ip")
  printf '%s -> %s | %s -> %s\n' "$fqdn" "$forward" "$ip" "$reverse"
  [[ "$forward" == "$ip" ]] || stop "Expected one A record for $fqdn pointing to $ip."
  echo "$reverse" | grep -Fixq "$fqdn." || stop "Check the PTR record for $ip."
}
check_dns "$esx_name" "$esx_ip"
check_dns "$vc_name" "$vc_ip"

cd "$base/mac"
read -r -p "After reviewing the VMware EULA, type ACCEPT to run the precheck: " answer
[[ "$answer" == ACCEPT ]] || stop "Cancelled."
"$cli" install --accept-eula --precheck-only --log-dir "$work" "$file"
echo "Precheck passed."
[[ "$mode" == deploy ]] || exit 0

echo "Confirm $vc_ip is reserved and unused, and $vm_name does not already exist on $esx_name."
read -r -p "Type DEPLOY to create $vm_name on $datastore: " answer
[[ "$answer" == DEPLOY ]] || stop "Cancelled before deployment."
exec "$cli" install --accept-eula --pause-on-warnings --log-dir "$work" "$file"
