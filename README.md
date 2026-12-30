# OpenWrt connectivity recovery

[Portfolio](https://github.com/MatthewSak/engineering-portfolio) · [Public case study](https://matthewsakhno.com/automating-captive-portal-reauthentication-student-residence-networks/)

| | |
|---|---|
| **Project** | Personal network reliability |
| **Platform** | OpenWrt |
| **My role** | Design, implementation, and validation |
| **Evidence** | Tested recovery after a disconnected internet session and after reconnecting to Wi-Fi |

My residence Wi-Fi could remain associated after my authorized internet session expired. My devices could communicate with the router, while internet access and remote access to my own devices stopped. I built a recovery check around what those devices needed to do.

## How I checked recovery

I handled two cases independently. A reconnect or reboot produces an interface event. An expired session can happen while the interface stays up, so I also checked on a schedule. Both checks used the same definition of working internet access.

An early test got a success response from the portal while the internet still failed. I changed the success criterion to an independent outbound request and logged the result. The important measurement was the first healthy request after recovery. [Read the full test write-up](https://matthewsakhno.com/automating-captive-portal-reauthentication-student-residence-networks/)

## How recovery is verified

```mermaid
flowchart LR
    Event["OpenWrt link event or scheduled check"] --> Probe["Independent outbound connectivity check"]
    Probe -->|"Healthy"| Log["Record the result"]
    Probe -->|"Session expired"| Portal["Renew the authorized portal session"]
    Portal --> Confirm["Check outbound connectivity again"]
    Confirm --> Log
```

A Wi-Fi association or successful portal response is only one part of the check. The project records independent internet connectivity before calling the session restored.

## Engineering report and project files

[Engineering report (PDF)](docs/engineering-report.pdf) · [LaTeX source](docs/engineering-report.tex)

- [Validation files and setup evidence](validation/README.md)
- [OpenWrt connectivity monitor and tests](monitor/README.md)
