# Deblois Tech — Security & Risk Assessment

**Document:** 05 — Security & Risk Assessment  
**Version:** 1.3  
**Date:** January 1, 2027  
**Status:** Design-stage assessment; treatments approved in principle; controls and residual risk not yet verified  
**Parent documents:** [Charter](01-definition-charter.md) · [Requirements](02-definition-requirements.md) · [HLD](03-design-high-level.md) · [LLD](04-design-low-level.md)

---

## 1. Purpose and scope

This assessment identifies the security, availability, integrity, confidentiality and operational risks of Deblois Tech and defines proportionate treatments. It supports a practical engineering environment that operates real personal and business services while providing a controlled learning platform. It is not a penetration test, audit, certification, or assessment of an installed system.

The scope includes the primary Proxmox host and optional nodes, physical and virtual networks, OPNsense, residential internet, CORE and SANDBOX workloads, AD DS, Microsoft Entra ID and Microsoft 365 integration, Jellyfin and public ingress, remote administration, storage and backups, observability, Git repositories, automation and CI/CD. Future capabilities are assessed when introduced. The environment does not require enterprise-grade redundancy from day one.

**Security principle:** protect the affected capability before relying on it, rather than blocking unrelated engineering work until all future controls exist. Document accepted limitations, implement controls progressively, and verify them before claiming reduced risk.

### 1.1 Responsibilities

| Role | Responsibility |
| --- | --- |
| Infrastructure owner / administrator | Own risk decisions, approve changes, protect credentials, review and verify controls, maintain evidence and recovery material. |
| Household recovery participant | Restore basic connectivity using the approved offline guide; no privileged infrastructure access. |
| External service providers | Operate their contracted services; provider availability, licensing and trust remain dependencies to evaluate. |

One person initially performs engineering and administration. A review or approval may be a documented self-review; do not claim independent segregation of duties where none exists.

## 2. Risk assessment methodology

Risk is scored qualitatively using likelihood (L) × impact (I). Inherent risk estimates exposure before the relevant controls; target residual risk estimates exposure **after** those controls have been implemented and verified. Scores are ordinal planning aids, not measured probabilities or precise loss forecasts. Record actual control effectiveness and reassess risk as evidence becomes available. Impact considers the highest material consequence across confidentiality, integrity, availability, business identity and recovery.

| Score | Likelihood | Impact |
| ---: | --- | --- |
| 1 | Rare — exceptional circumstances | Negligible — minimal disruption, no meaningful loss |
| 2 | Unlikely — credible but not expected | Minor — limited, recoverable disruption |
| 3 | Possible — plausible under normal operating conditions | Moderate — material but contained interruption or loss |
| 4 | Likely — recurring exposure or foreseeable error | Major — important services or data materially affected |
| 5 | Almost certain — expected repeatedly without controls | Severe — critical network/business identity loss, broad compromise or irrecoverable important data |

### 2.1 Risk matrix

Rows represent likelihood; columns represent impact. L = Low, M = Medium, H = High, C = Critical.

| Likelihood ↓ / Impact → | 1 Negligible | 2 Minor | 3 Moderate | 4 Major | 5 Severe |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 Almost certain | 5 M | 10 M | 15 H | 20 C | 25 C |
| 4 Likely | 4 L | 8 M | 12 H | 16 H | 20 C |
| 3 Possible | 3 L | 6 M | 9 M | 12 H | 15 H |
| 2 Unlikely | 2 L | 4 L | 6 M | 8 M | 10 M |
| 1 Rare | 1 L | 2 L | 3 L | 4 L | 5 M |

| Rating | Score | Acceptance policy |
| --- | --- | --- |
| Low | 1–4 | Generally acceptable; record the treatment and monitor material changes. |
| Medium | 5–11 | Accept with documented justification and applicable verification. |
| High | 12–19 | Explicitly review and mitigate, or document justified owner acceptance with compensating controls and review triggers. |
| Critical | 20–25 | Resolve before activating the affected capability. Unrelated safe work may continue. |

Treatment options are mitigate (reduce likelihood or impact), avoid (do not activate the exposure), accept (explicitly retain the risk), and transfer (where an appropriate external arrangement exists; accountability remains with the owner). No insurance or contractual risk transfer is assumed.

```mermaid
flowchart TD
    identify["Identify asset, threat and vulnerability"] --> score["Estimate inherent likelihood and impact"]
    score --> treatment["Select proportionate treatment"]
    treatment --> gate["Implement applicable controls"]
    gate --> verify["Verify controls and recovery"]
    verify --> residual["Reassess residual risk"]
    residual --> decision{"Acceptable for this capability?"}
    decision -->|No| treatment
    decision -->|Yes| accept["Record acceptance and operate"]
    accept --> change["Review after changes, incidents or new evidence"]
    change --> identify
```

## 3. Asset classification

Criticality reflects the consequence of compromise, unavailability or loss, not just usage frequency. Dependencies may inherit criticality. A disposable SANDBOX VM is low-value as data but may still be a high-risk entry point if poorly isolated.

| Asset | Criticality | Rationale / protection objective |
| --- | --- | --- |
| Microsoft 365 tenant and business identity | Critical | Business email and cloud access; independent cloud recovery and strong authentication. |
| Administrative credentials and recovery material | Critical | Prevent control-plane compromise; restricted access and independent recovery. |
| Residential internet | Critical | Household continuity; independent manual fallback. |
| Physical and virtual network infrastructure | Critical | Shared transport and connectivity; segmentation, controlled changes and recovery. |
| OPNsense | Critical | Gateway and policy enforcement; protect configuration and independent fallback. |
| Primary physical Proxmox host | Critical (availability dependency) | Hosts initial gateway and local services; no automatic failover assumed. |
| Active Directory | High | Local identity, DNS and hybrid synchronization dependencies. |
| Proxmox management plane | High | Privileged access to all hosted workloads; compromise may have severe consequences. |
| Infrastructure Git repositories | High | Desired configuration, history and automation trust. |
| Terraform / OpenTofu state | High | Resource mappings and sensitive data; protected independent storage and version recovery. |
| Independent backups | High | Recovery of irreplaceable configuration and service data. |
| Jellyfin | Medium | Useful operational service, isolated from critical identity. |
| Monitoring infrastructure | Medium | Detection and investigation; independent heartbeat reduces blind spots. |
| Replaceable movie library | Low | Loss accepted; excluded from mandatory backup. |
| Disposable SANDBOX VMs | Low | Rebuildable; isolation still required to protect other assets. |

## 4. Threat model and trust boundaries

The network is not a single trusted environment. OPNsense enforces routed default-deny boundaries; same-VLAN traffic also requires endpoint controls where relevant. The hypervisor is a shared privileged control plane. Cloud identity, public software sources, remote devices and repositories introduce additional trust boundaries. The arrows below represent permitted or constrained design paths, not a complete live firewall ruleset.

```mermaid
flowchart TB
    internet["Internet / external clients"]
    remote["Authorized remote admin device"]
    cloud["Microsoft 365 / Entra ID"]
    publicgit["Public Git and third-party dependencies"]
    subgraph local["Local infrastructure - shared physical failure domain"]
        fw["OPNsense - default deny"]
        dmz["DMZ reverse proxy"]
        media["MEDIA - Jellyfin local accounts"]
        core["CORE - operational AD and private apps"]
        sync["Restricted identity sync agent"]
        mgmt["Management - hypervisor and monitoring"]
        auto["AUTOMATION - trusted runner"]
        res["Residential / IoT / Guest - separate zones"]
        lab["SANDBOX - controlled pilot exceptions"]
        fw -->|"HTTPS ingress only"| dmz
        dmz -->|"Approved upstream via firewall"| media
        fw -->|"Authorized admin paths"| mgmt
        fw -->|"Explicit service policy"| res
        fw -->|"Scoped routes"| lab
        fw -->|"Explicit service policy"| core
        core --> sync
        auto -->|"Scoped API / management"| mgmt
    end
    internet --> fw
    remote -->|"Encrypted VPN"| fw
    sync -->|"Scoped outbound synchronization"| cloud
    publicgit --> validation["Unprivileged hosted validation"]
    publicgit -->|"Reviewed pinned source"| trusted["Authorized local or isolated trusted execution"]
    protected["Protected runtime inputs"] --> trusted
    trusted -->|"Approved jobs"| auto
    media -.-> denied["Operational AD access denied"]
    mgmt -.-> heartbeat["Independent external heartbeat monitor"]
    local -.-> backup["Independent backup storage"]
```

### 4.1 Threat categories and assumptions

| Category | Representative exposure | Relevant risks |
| --- | --- | --- |
| External security | Public media exploitation, stolen credentials or VPN keys, third-party software compromise | R-003, R-004, R-007, R-008, R-016 |
| Internal security | Compromised household/IoT device, unsafe experiment, misuse of privileges | R-004, R-006, R-012, R-014 |
| Human error | Incorrect routing, directory synchronization, destructive IaC changes, accidental disclosure | R-002, R-005, R-006, R-012, R-015 |
| Technology failure | Host/disk failure, backup corruption, resource contention, loss of monitoring | R-001, R-009, R-010, R-013, R-017, R-018 |
| Environmental / dependency failure | Site disaster, power or ISP outage, unavailable administrator, cloud provider disruption | R-001, R-011, R-016, R-017, R-019 |

The initial site has no guaranteed compute, switch, storage or power redundancy. An independent ISP router can address a local gateway failure, not an ISP-wide outage. Cloud services may have independent provider failures. No disaster-recovery capacity, public IP, licensing entitlement, functioning alert path or successful restoration is assumed until qualified.

### 4.2 Public-first disclosure boundary (CR-023)

Public by default, restricted by necessity. Reviewed actual RFC 1918 infrastructure addresses, VLANs, role hostnames, infrastructure hardware/VM/service inventory, port-role mappings, non-sensitive desired configuration and sanitized evidence may be published. Exclude credentials, recovery codes, private keys, state/plan files, raw backups, personal identifiers (including client MACs and serial numbers), sensitive account/tenant identifiers, live WAN endpoints and sensitive ingress details, unredacted logs and exploit-enabling unresolved weaknesses. Review combinations of otherwise innocuous data; never rely on address secrecy as an access control. Store restricted material outside the public repository in appropriate protected storage; create a private repository only for a demonstrated need for restricted version-controlled material.

Internal addressing and topology can aid lateral-movement reconnaissance after compromise; this exposure is consciously accepted subject to publication review and enforced controls. Public media/VPN paths still create exposure. R-015 remains 16 inherent / 8 target residual as a provisional qualitative target; review after actual disclosure/ingress changes, and reassess before operational acceptance. No reduction in other security controls is implied.

## 5. Risk register

The following register consolidates the approved design discussions. All controls are planned unless implementation evidence is attached later. The owner has approved the treatment direction and explicitly accepted initial limitations; this is not operational acceptance of untested residual scores. All risks are owned by the infrastructure owner. R-012–019 were approved as aggregate scores; factor splits below are proposed interpretations for consistent traceability, not separately measured or approved probabilities.

### 5.1 Risk summary

| ID | Risk | Inherent L × I | Target residual L × I | Treatment / status |
| --- | --- | --- | --- | --- |
| R-001 | Physical Proxmox host failure | 3 × 5 = 15 H | Household: 3 × 3 = 9 M; full local infrastructure: 3 × 5 = 15 H | Mitigate household interruption; accept shared-host limitation initially, conditional on fallback and backups. |
| R-002 | Administrative lockout | 4 × 4 = 16 H | 4 × 2 = 8 M | Mitigate; verify independent local access. |
| R-003 | Public media application compromise | 4 × 5 = 20 C | 2 × 3 = 6 M | Mitigate; do not expose before controls pass. |
| R-004 | Privileged AD credential compromise | 3 × 5 = 15 H | 2 × 5 = 10 M | Mitigate; PAW-style VM progressive. |
| R-005 | Hybrid identity misconfiguration | 3 × 5 = 15 H | 1 × 5 = 5 M | Mitigate; optimistic target conditional on verified scoping and matching. |
| R-006 | Accidental infrastructure destruction | 4 × 4 = 16 H | 2 × 4 = 8 M | Mitigate before privileged IaC operations. |
| R-007 | Compromised automation runner | 4 × 5 = 20 C | 2 × 5 = 10 M | Mitigate before privileged execution. |
| R-008 | Software supply chain compromise | 3 × 5 = 15 H | 2 × 5 = 10 M | Mitigate with trusted dependency controls. |
| R-009 | Primary storage failure | 4 × 4 = 16 H | 4 × 2 = 8 M | Mitigate recovery impact; no initial redundant disks. |
| R-010 | Backup corruption or compromise | 3 × 5 = 15 H | 2 × 5 = 10 M | Mitigate; verify restore and independent access. |
| R-011 | Site-level disaster | 2 × 5 = 10 M | 2 × 5 = 10 M initially | Temporarily accepted; off-site copies required later. |
| R-012 | Network misconfiguration | 4 × 5 = 20 C | 2 × 5 = 10 M | Mitigate before gateway cutover; severe scope remains possible. |
| R-013 | Resource exhaustion | 4 × 4 = 16 H | 2 × 4 = 8 M | Mitigate through capacity and admission controls. |
| R-014 | Compromised residential or IoT device | 3 × 5 = 15 H | 2 × 3 = 6 M | Mitigate by segmentation and endpoint controls. |
| R-015 | Public repository information disclosure | 4 × 4 = 16 H | 2 × 4 = 8 M | Mitigate before publication. |
| R-016 | Loss or compromise of remote administration | 3 × 4 = 12 H | 2 × 3 = 6 M | Mitigate; local recovery; no independent remote console assumed. |
| R-017 | Undetected infrastructure failure | 3 × 4 = 12 H | 2 × 3 = 6 M | Mitigate through health checks and independent detection. |
| R-018 | Software licensing or support issues | 3 × 3 = 9 M | 1 × 3 = 3 L | Mitigate; verify entitlement and lifecycle before use. |
| R-019 | Administrator unavailability | 3 × 4 = 12 H | 2 × 3 = 6 M | Mitigate through offline recovery and documentation; retain single-admin limitation. |

H = High; M = Medium; C = Critical; L = Low. A reduced score is a conditional design target, not current measured risk. In particular, R-001's household mitigation must not be mistaken for restoration of AD, Jellyfin or the management plane. R-005's likelihood of 1 is a target requiring convincing evidence; retain a higher score if controls or account matching remain uncertain. Future PAW, PBS and off-site controls do not count as implemented baseline protection.

```mermaid
flowchart LR
    subgraph critical["Critical inherent risks"]
        r3["R-003 Public application"]
        r7["R-007 Runner compromise"]
        r12["R-012 Network configuration"]
    end
    r3 --> g1["Verify isolation and HTTPS before public ingress"]
    r7 --> g2["Verify trust and credentials before privileged jobs"]
    r12 --> g3["Verify fallback and management before gateway cutover"]
    g1 --> review["Reassess residual risk at capability gate"]
    g2 --> review
    g3 --> review
```

### 5.2 Detailed treatments and evidence

Each row connects the threat and vulnerable condition to a concrete treatment and a verification outcome. Detailed commands and tests belong in Documents 06–07. Evidence must be dated and tied to the relevant configuration version, with sensitive output retained privately.

| ID | Vulnerability / consequence | Required treatment and limitations | Verification evidence / activation gate |
| --- | --- | --- | --- |
| R-001 | Single host or primary disk outage stops gateway and local VMs. | Original ISP router manual fallback for household only; independent backups and local console. No automatic failover. External heartbeat when available. | Demonstrate basic internet recovery with host unavailable; measure time; prove protected networks remain isolated; verify backup recovery separately. |
| R-002 | Network, firewall or bridge changes disconnect management. | Physically secured emergency management access, independent local credentials, console and known-good configuration. | Recover management with routing/DNS unavailable; demonstrate rollback or restore. |
| R-003 | Vulnerability in Jellyfin or proxy permits access, lateral movement or data tampering. | Separate DMZ proxy and MEDIA VM, default-deny, no production AD connectivity, independent accounts, TLS, supported patched images, least privileges, read-only media and restricted egress. | Confirm only approved WAN ingress, correct TLS, denied access to CORE/management/AD, limited backend permissions and usable local/remote playback. |
| R-004 | Domain admin or sync privileges enable broad identity compromise. | Separate accounts, scoped delegation, LAPS, security baselines, directory audit, cloud-only admins, supported AD backups. Harden administration immediately; dedicated administrative VM later. | Verify role separation, audit events and recovery accounts; no routine Domain Admin use; test supported AD restore. Qualify PAW before reliance. |
| R-005 | Incorrect sync scope, deletion or account matching affects existing business identity. | PHS, approved OUs, excluded privileged/service/test objects by default, scoped unlicensed pilot, verify matching, deletion protection where supported, cloud-only emergency access and sync monitoring. Destructive tests require isolated tenant/environment or deferral. | Pilot synchronization and attribute review; verify no unexpected objects or deletions; independently authenticate to cloud during local outage before production matching. |
| R-006 | Broad IaC root/state or credentials allow accidental destruction. | Separate FOUNDATION/CORE/SANDBOX roots, state and permissions, reviewed plans and explicit applies, appropriate destruction guards, backups and independent bootstrap. | Provision/teardown isolated test resource; verify SANDBOX cannot modify critical resources; restore or import state in a controlled exercise. |
| R-007 | Untrusted workflow, runner credential or host compromise reaches management. | Private trusted runner jobs only, separate credentials and scoped network paths, protected workflow review, no root credentials or untrusted PR execution. Prefer short-lived credentials where supported. | Demonstrate untrusted jobs cannot reach runner; confirm token and network scopes; verify approval mechanism actually works under selected subscription. |
| R-008 | Malicious or vulnerable provider, action, image or package executes trusted code. | Trusted sources, reviewed pins/lock files, full SHA for third-party Actions, controlled image versions/digests, vulnerability and secret scanning, automatic update proposals with explicit production approval. | Inspect dependency versions and validation output; demonstrate update proposal, test, approval and rollback capability. |
| R-009 | Single primary disk fails or thin pool becomes exhausted. | Independent backups, SMART and pool monitoring, capacity headroom, single-owner media disk, protected OS/configuration and verified backup exclusions. | Restore representative guest and important configuration from independent storage; verify capacity alerts and no unprotected irreplaceable state. |
| R-010 | Connected backups are corrupted, deleted, encrypted or inaccessible. | Restricted access, independent recovery credentials/keys, integrity checks, supported test restores, disconnected copy/rotation where practical, future independent PBS. | Restore from independent copy without relying on failed local identity; verify backup retention and failed-backup detection. |
| R-011 | Fire, flood, theft or similar event destroys local host and backups. | Initially accept site-level risk; later encrypted off-site copies of irreplaceable data, independent keys and 3-2-1 target. | When introduced, demonstrate off-site retrieval, decryption and restoration. Until then, record accepted limitation. |
| R-012 | Incorrect VLAN tags, firewall rules, DHCP/DNS or WAN attachment breaks service or exposes networks. | Default-deny, explicit aliases, qualified switch/AP, isolated WAN bridge, IPv6 parity, controlled change, fallback and local rollback. | Verify permitted and prohibited paths, WAN isolation, DHCP/DNS separation, management recovery and household fallback before cutover. Repeat affected checks after relocation or ISP changes (Document 07 §6). |
| R-013 | 16 GiB host cannot safely sustain all target workloads; CPU, RAM or disk contention affects CORE. | No deliberate RAM overcommit; measured resource admission, stop SANDBOX first, monitor contention and pool capacity, expand when justified. | Measure baseline and concurrent workload performance; verify usable reserve, service health and limits before adding workloads. |
| R-014 | Untrusted residential, guest or IoT devices access critical services. | Separate zones, guest client isolation, explicit media paths, endpoint firewalls, restricted management, approved domain pilot exceptions only. | Verify Guest/IoT cannot reach management, AD or private media endpoints. Test approved Residential HTTPS and same-zone isolation. Repeat after proxy cutover and rollback. |
| R-015 | Public Git history, inventory, logs, state, screenshots or configuration disclose sensitive data or provide reconnaissance for a later compromise. | Reviewed actual internal IPAM and non-sensitive configuration permitted; restrict sensitive fields, scan for secrets, review combinations of disclosures and rotate exposed credentials. Enforce segmentation/authentication independently of address secrecy. | Review changes/history, validate publication exclusions and runner isolation, record scan/review results. |
| R-016 | ISP, gateway or VPN failure removes remote access; stolen device/key may enable unauthorized access. | Unique per-device WireGuard keys, revocation, split tunnel and scoped routes, service-level MFA where supported, encrypted trusted endpoints and local console. No native WireGuard interactive MFA or independent remote console assumed. | Verify authorized and denied routes, revocation and supported MFA; demonstrate local recovery. If stronger user authentication is required, approve alternative before activation. |
| R-017 | Monitoring is co-located with failed services or only checks process health. | Functional black-box checks plus internal metrics/logs; independent external heartbeat/notification; minimal baseline checks before full observability stack. | Simulate a service failure and loss of heartbeat; verify actionable notifications through an independent path. |
| R-018 | Unconfirmed entitlement, incompatible feature or end-of-support software introduces operational/legal/security risk. | Confirm production Windows/CAL rights, supported OS/agent/provider versions and actual licensing; document upgrade plan and optional licensed features. | Record entitlement and compatibility privately; verify supported configuration before operational use. |
| R-019 | Sole administrator unavailable, leaving household without internet or services without recovery. | Offline household recovery guide, labelled equipment, nonprivileged fallback, independently accessible restricted recovery material and documented maintenance. | A nontechnical participant restores basic internet without privileged credentials; measure and record outcome. Full infrastructure administration still depends on authorized expertise. |

## 6. Security control architecture

### 6.1 Network continuity and recovery

```mermaid
flowchart TB
    subgraph normal["Normal operation"]
        isp1["ISP handoff"] --> fw["Virtual OPNsense on Proxmox"]
        fw --> lan["Managed switch and segmented AP"]
        lan --> devices["Household and authorized services"]
    end
    subgraph emergency["Emergency household continuity"]
        isp2["Working ISP handoff"] --> ispRouter["Original ISP router in routing mode"]
        ispRouter --> home["Household clients only"]
        protected["Protected infrastructure VLANs"]
        failed["Proxmox / OPNsense unavailable"] -.-> protected
    end
    normal -.->|"Manual fallback after gateway failure"| emergency
```

Retain the original ISP router. Confirm the ability to recover routing mode, DHCP and Wi-Fi independently of Proxmox. The offline guide and cable labels must allow a nontechnical household member to restore basic internet without privileged infrastructure access. The provisional target is 15 minutes under functioning ISP/router conditions; measure during acceptance. This is not automatic failover and does not restore local infrastructure. Full OPNsense recovery retains its 24-hour design RTO, subject to compatible hardware and backups; a failed ISP cannot be repaired by switching routers.

### 6.2 Public application and identity separation

```mermaid
flowchart LR
    users["Authorized media users"] -->|"HTTPS"| proxy["DMZ reverse proxy"]
    proxy -->|"Restricted upstream"| jelly["MEDIA Jellyfin - local accounts"]
    jelly --> library["Read-only replaceable media"]
    jelly -.-> blocked["No operational directory access"]
    subgraph trusted["Trusted internal identity integration"]
        ad["Operational AD"] -->|"Scoped LDAPS / role mapping"| grafana["Internal Grafana or approved internal app"]
        ad -->|"Scoped PHS sync"| entra["Microsoft Entra ID"]
        emergency["Cloud-only recovery admin"] --> entra
    end
    subgraph experiment["Isolated identity learning"]
        testad["Disposable test directory"] --> testmedia["SANDBOX Jellyfin LDAP experiment"]
    end
```

Production Jellyfin retains independent application accounts and passwords. Centralized authentication remains a learning goal for trusted internal applications, including Grafana group mapping where supported, Windows file services or Linux identity integration. Test public-facing application integration in isolated SANDBOX with disposable credentials; do not create a dependency from MEDIA to operational AD. A reverse proxy reduces direct backend exposure, but cannot by itself prevent application exploitation.

For hybrid identity, maintain separate cloud-only administrative recovery, test pilot synchronization and existing account matching, exclude privileged identities, and keep destructive experiments separate. A future hardened administrative VM (`paw-01`) supports privileged sessions after capacity and licensing qualification. It is logically isolated, not a physically independent PAW. Trusted endpoints, hypervisor integrity, role separation and local recovery remain essential before that VM exists.

### 6.3 Automation trust and software updates

```mermaid
flowchart LR
    sources["Trusted providers, Actions and images"] --> propose["Automated dependency update proposal"]
    propose --> review["Review versions, lock files and provenance"]
    review --> validate["Hosted static validation and scans"]
    validate --> test["SANDBOX functional validation"]
    test --> decision{"Operational approval?"}
    decision -->|No| hold["Hold / revise"]
    decision -->|Yes| apply["Trusted scoped deployment"]
    apply --> verify["Verify service health"]
    verify --> rollback["Rollback if required"]
```

Keep public code reusable and parameterized; do not register privileged runners to the public repository or run its workflows on them. Execute a reviewed pinned revision locally, or use an isolated trusted workflow with a minimal private execution repository only if needed. Separate state and permissions for FOUNDATION, CORE and SANDBOX. Protect state outside Git with locking, encryption, version recovery and access controls. Keep deployment secrets separate, restrict credentials, redact logs and review operational plans. Validate dependency updates promptly; automatic detection does not authorize automatic production deployment. A pinned dependency can still be vulnerable or malicious, so review and patch it deliberately.

### 6.4 Backup and recovery maturity

On the initial Acer, the OS, guests and any bulk virtual disk share one physical HDD. Treat loss of that disk as loss of all local copies (R-001, R-009). Check the extended SMART result, thin-pool data and metadata, and workload performance before persistent admission. Independent recovery and a representative restore remain required before relying on protected state.

```mermaid
flowchart LR
    primary["Primary system and irreplaceable service data"] --> baseline["Initial independent external HDD"]
    primary -.-> pbs["Later independent physical backup server"]
    pbs -.-> offsite["Later encrypted off-site recovery copy"]
    baseline --> restore["Verified restore capability"]
    pbs -.-> restore
    offsite -.-> restore
    keys["Independent recovery credentials and keys"] --> restore
```

The baseline protects important data independently of primary storage. A connected external drive is still susceptible to shared compromise and site loss. Disconnect or rotate copies where practical while preserving the agreed recovery frequency; check that backups actually complete. The later target is 3-2-1 for irreplaceable data: three total copies, two distinct media/storage types and one off-site. Use encryption with recovery keys accessible independently of the failed site. Protect AD-supported recovery material, Proxmox/OPNsense configuration, application metadata, relevant source and IaC state recovery copies. Exclude replaceable movie files and disposable SANDBOX guests. Git or remote state alone is not proof of recoverability.

### 6.5 Control priorities and capability gates

The following table is the handoff to the Implementation and Verification Plans. Baseline controls apply when the corresponding capability is activated, not universally before installing the hypervisor. Progressive controls have explicit triggers rather than blocking unrelated work. The actual sequencing, test IDs and commands will be defined in Documents 06 and 07.

| Capability | Mandatory before reliance or exposure | Progressive / later improvements | Risks |
| --- | --- | --- | --- |
| Proxmox and local storage | Supported software, secure independent admin credentials, restricted management, capacity qualification; independent backups before important data/services are relied upon | Extra compute, additional storage and optional clustering when justified | R-001, R-002, R-009, R-013, R-018 |
| Household gateway and network cutover | Qualified equipment, WAN isolation, default-deny zones, management recovery, tested ISP fallback and offline household guide | Dedicated physical firewall, UPS or redundant network equipment if availability needs justify | R-001, R-002, R-012, R-014, R-019 |
| Operational AD and hybrid identity | Valid licensing, supported OS, separate privileged accounts, scoped pilots, secure recovery, supported backup/restore; independent cloud access and matching verification before sync | Hardened admin VM, additional DC, advanced licensed identity controls | R-004, R-005, R-010, R-018 |
| Local and public Jellyfin | Dedicated MEDIA zone, local accounts, protected configuration and trusted local HTTPS. Verify proxy reachability, TLS, patch level and isolation before publication. Retire direct client access at cutover. | Enhanced login abuse detection and automated scanning; isolated LDAP experiments | R-003, R-008, R-014 |
| Remote administration | Approved encrypted access, unique keys, scoped routes, revocation, service MFA where supported and independent local recovery | Stronger user-authenticated access or independent remote console if justified | R-002, R-016 |
| Infrastructure automation and CI/CD | Reviewed code, environment-specific access/state, protected secrets, safe change approval, dependency review; trusted runner boundary before privileged execution | Automated vulnerability scanning, ephemeral runners and centralized secrets | R-006, R-007, R-008, R-015 |
| Observability | Basic service checks and backup-failure awareness as relevant; functional probes and independent alerting before claiming monitoring capability | Dedicated metrics/logging stack, richer alerts and service dashboards | R-010, R-013, R-017 |
| Recovery | Independent backup media, protected keys/credentials, documented restoration and successful representative restore before reliance | Separate physical PBS, encrypted off-site 3-2-1 recovery (required later) | R-001, R-009, R-010, R-011 |
| Public portfolio | Review content and Git history, allow reviewed non-sensitive inventory; remove secrets and sensitive operational identifiers, distinguish plan from verified results | Automated publication/security checks and documented sanitized case studies | R-015 |

If a gate fails, defer or restrict the affected capability (for example, keep Jellyfin local rather than exposing it). Do not treat an optional future PAW, PBS or off-site copy as a prerequisite for unrelated initial configuration. Do not treat absent mandatory controls as accepted by default.

## 7. Residual risk and acceptance

### 7.1 Explicit initial limitations

| Risk | Accepted limitation | Conditions and review trigger |
| --- | --- | --- |
| R-001 / R-012 | Shared Proxmox and virtual firewall failure domain; no automatic failover. Full local outage remains High. | Verify independent household fallback before cutover, preserve backups and local access; revisit after prolonged outages, relocation or increased availability needs. |
| R-004 / R-005 | One operational domain supports controlled pilot testing; no separate permanent production clone. | Strict scope and privileged boundaries; isolate destructive experiments. Reassess before tenant synchronization or directory-wide changes. |
| R-009 / R-010 | No initial redundant primary storage or separate physical PBS. | Independent backup medium and tested restoration required; review failed backups or increased critical data. |
| R-011 | Site-level loss remains Medium until off-site protection exists. | Owner accepts temporarily; encrypted off-site recovery is a later required capability. Revisit when important data grows, storage is acquired or operational stakes change. |
| R-016 / R-019 | No independent remote console or second infrastructure administrator; household fallback is intentionally limited. WireGuard has no native interactive user MFA. | Use device-key controls, service MFA where supported and local recovery; review lost devices, unauthorized access or increased remote-access requirements. |
| R-013 | Initial compute cannot run the complete target inventory simultaneously. | Limit concurrency and prioritize CORE; qualify upgrades only when justified. |

The owner has approved these design-stage treatments and the initial site-disaster risk acceptance. Operational acceptance remains conditional on evidence. No residual score is represented as an achieved result. Critical risks must be treated to an acceptable level before activating the exposed capability. High residual risks require a specific recorded justification and owner review; the accepted shared-host limitation is not a blanket exemption from network or backup testing.

### 7.2 Future improvements and triggers

| Improvement | Trigger / prerequisite | Expected risk reduction |
| --- | --- | --- |
| Dedicated administrative VM | Sufficient RAM, supported Windows platform/licensing and trusted access | R-004, R-016 |
| Dedicated physical firewall | Availability needs or budget justify removing host dependency | R-001, R-012 |
| Independent physical PBS | Qualified spare hardware and storage | R-009, R-010 |
| Encrypted off-site backup | Suitable independent storage, manageable recurring cost and recovery key design | R-011 |
| Expanded monitoring / automatic dependency checks | Capacity and automation foundations available | R-008, R-013, R-017 |
| Additional compute / optional clustering | Measured contention and hardware qualification | R-013; R-001 only if genuine recovery/failover is designed |

These are delivery-backlog inputs, not authorization to purchase equipment or install future systems.

## 8. Traceability and security review

| Requirements | Risk coverage | Design / verification focus |
| --- | --- | --- |
| FR-001–005, FR-032; NFR-001, NFR-004, NFR-012 | R-001, R-002, R-012–014, R-016 | Host qualification, isolated zones, controlled administration and capacity. |
| FR-006–009, FR-025–031; NFR-002, NFR-005 | R-004, R-005, R-018 | Privilege separation, scoped identity, cloud independence and licensing. |
| FR-010, FR-012–014 | R-003, R-009–011, R-014 | Media trust boundary, persistent data, backup and restore. FR-011 remains retired. |
| FR-015–021; NFR-003, NFR-009, NFR-010 | R-006–008, R-015 | Repeatable automation, controlled changes, dependency and runner security. FR-020–021 remain future. |
| FR-022–024; NFR-006–008, NFR-011 | R-001, R-002, R-009–013, R-015–017, R-019 | Detection, recovery objectives, restoration evidence and household continuity. |
| NFR-013–014 | R-001, R-009–011, R-013, R-018–019 | Portable configuration, independent recovery, justified expansion and support. |

### 8.1 Change control and reassessment

Review this assessment at least annually and whenever a material architectural change, incident, security advisory, new public service, identity integration, licensing change, relocation, or failed recovery test alters the risk profile. Record the owner, affected risk ID, evidence, updated likelihood/impact, acceptance decision and review trigger. Do not overwrite the history of previous accepted risk; maintain changes through Git and relevant restricted operational records.

For an incident, prioritize containment, preservation of necessary evidence, credential revocation where relevant, recovery from known-good state and subsequent risk reassessment. Actual incident response procedures and detailed restoration steps belong in operational runbooks, not this assessment. Keep sensitive vulnerability findings, restricted configuration fields, credentials and personal data out of public documentation. Reviewed non-sensitive actual internal configuration may be published. A public portfolio can include sanitized risk reasoning, mitigation design and verified outcomes without publishing exploitable operational details.

### 8.2 Parent document reconciliation and lifecycle handoff

| Change | Resolution |
| --- | --- |
| CR-020 — Household internet continuity | Requirements v0.5, HLD v0.9 and LLD v1.1 specify independent ISP-router fallback, offline nontechnical guide and provisional recovery target. |
| CR-021 — Application authentication boundary | Requirements v0.5, HLD v0.9 and LLD v1.1 specify independent operational Jellyfin authentication and isolated directory experimentation. |
| CR-023 — Public-first monorepo | Reviewed actual IPAM, colocated templates, grouped executable code and isolated privileged execution; R-015 treatment refined. |
| CR-022 — Privileged administrative environment | HLD v0.9 and LLD v1.1 include future dedicated administrative VM and trust/qualification constraints. |
| Related consistency refinements | Later off-site recovery requirement, controlled dependency updates, current parent references and sole public LLD policy incorporated. Charter v0.4 remains valid. |

| Next document / milestone | Required output |
| --- | --- |
| 06 — Implementation Plan | Dependency map, initial work packages, prerequisite qualification, security gates, rollback checkpoints, later enhancements with hardware/licensing/learning triggers. |
| 07 — Verification & Acceptance Plan | Test cases linked to requirements, risk IDs and work packages; expected results, failure handling, evidence and acceptance criteria. |
| Ready-to-build review | Confirm selected initial scope, design, risks, dependencies and applicable gates. Do not require unrelated future capabilities. |
| Implementation and operations | Record actual configurations privately, publish sanitized engineering evidence, verify controls and reassess residual risk before reliance. |

No hardware, licensing, ISP or service compatibility has been independently verified by this document. No scan, deployment, recovery test, vulnerability finding or operational acceptance is claimed. Design diagrams are logical and illustrative; reviewed actual internal interfaces and addresses may be published in inventory; secrets and sensitive recovery instructions remain restricted.

---

**Revision History**

| Version | Date | Change |
| --- | --- | --- |
| 1.3 | January 1, 2027 | Align media access and storage ownership checks with the LLD. |
| 1.2 | January 1, 2027 | Recheck network controls after relocation. |
| 1.1 | December 2, 2026 | CR-023: refine R-015 disclosure treatment and privileged execution boundary; retain provisional risk scores. |
| 1.0 | December 1, 2026 | Initial approved design-stage assessment; 19 risks, asset classification, treatments, progressive controls, conditional residual targets and lifecycle handoff. |

**Document Maintenance:** Maintain this assessment alongside the authoritative public design. Review after material change or incident and at least annually. Keep sensitive operational evidence separately. The Implementation Plan and Verification & Acceptance Plan define execution and validation, respectively.
