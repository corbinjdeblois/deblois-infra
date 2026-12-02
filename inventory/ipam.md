# IP Address Management (IPAM)

**Owner:** Infrastructure administrator  
**Last reviewed:** Not yet populated

Authoritative record of actual internal infrastructure address assignments. Add planned/reserved addresses only when deliberately allocated; mark Active only after inspection. Record retired assignments without reusing them accidentally. Do not track transient household DHCP leases here.

## Networks

| VLAN / routed zone | Name | CIDR | Gateway | DHCP range or none | DNS role | Status | Reference |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Address assignments

| Address / prefix | VLAN / zone | Host or service ID | Interface role | Assignment (static/reserved/dynamic) | Status | Last verified | Reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Review notes

- Check duplicate assignments, subnet overlaps, reservation conflicts and retired records.
- Link hardware/VM/service IDs rather than duplicating their specifications.
- Design examples in Document 04 are not evidence of current assignments.

Publication review: omit credentials, sensitive identifiers, WAN endpoints, personal device details, unredacted logs, backups and unresolved exploitable weaknesses. Keep restricted material in protected storage. Mark unknowns as TBD, not verified.
