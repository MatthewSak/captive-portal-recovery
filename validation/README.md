# Connectivity recovery validation

[Recovery diagram](recovery-flow.mmd) summarizes the checks described in my OpenWrt write-up. An interface event handles reconnects, while a scheduled check can detect session expiry with the wireless link still up. The confirmation step uses an independent reachability check. [Published case study](https://matthewsakhno.com/automating-captive-portal-reauthentication-student-residence-networks/)

The initial success signal from the portal alone proved insufficient during testing. The independent check let me identify the first healthy outbound request after recovery. The diagram is a documentation artifact. Running the local setup requires an authorized account and device-specific configuration.
