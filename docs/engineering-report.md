# OpenWrt Connectivity Recovery

**Matthew Sakhno · Engineering report**

## Problem and boundary

An OpenWrt router serving my own devices could stay connected to the residence access point after my authorized upstream session expired. Local routing still worked while internet and remote access failed. The project detects this difference and restores an authorized session.

## Recovery architecture

| Trigger | What it observes | Design purpose |
|---|---|---|
| Interface-up event | A fresh association or WAN interface coming up after a reboot | Check connectivity promptly after a visible link change. |
| Scheduled check | A link that remains up while its upstream session expires | Catch a failure the interface event cannot see. |
| Independent verification | An ordinary outbound request after the recovery attempt | Determine whether usable internet access returned. |

Both triggers lead to the same reachability decision. A healthy check exits immediately. After a recovery attempt, a separate outbound request decides the result and the timestamp is logged. The [recovery diagram](../validation/recovery-flow.mmd) shows the control flow without identifying any network endpoint.

## Test design

| Scenario | Trigger under test | Evidence to record |
|---|---|---|
| Reassociation or reboot | Interface event | Interface-up time and the first healthy outbound request. |
| Existing session expires while connected | Scheduled check | First failed check, recovery attempt, and first healthy outbound response. |
| Portal acknowledges while forwarding is unavailable | Independent verification | The acknowledgment and the separate failed or successful reachability check. |

An early test produced a portal success response while internet access still failed. That result exposed the most important design error. I changed the criterion to the first healthy outbound request and tested recovery both after a disconnected internet session and after reconnecting to Wi-Fi.

## Reproduction scope

The documented architecture is for an authorized lab or personal network. The public material includes a conceptual diagram and test method. Availability distributions, provider-specific configuration, and raw network records are outside the evidence in this repository.

[Public case study and observed failure](https://matthewsakhno.com/automating-captive-portal-reauthentication-student-residence-networks/)
