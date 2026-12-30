# OpenWrt upstream connectivity monitor

This monitor adapts the independent HTTP 204 probe, timeouts, locking and timestamped status output from Matthew Sakhno’s OpenWrt recovery project. It checks whether the router can make a new outbound request after an interface reconnect or during a scheduled health check. A successful response from a login page can have status 200. This monitor requires HTTP 204 from the configured probe and does not follow redirects.

## Run

The script uses POSIX shell and curl. Run it on a router you administer. The default probe URL accepts ordinary HTTPS connections and returns HTTP 204. You can point the check at your own independent HTTP or HTTPS endpoint with the same response.

```sh
sh monitor/check-connectivity.sh
```

| Setting | Default | Purpose |
| --- | --- | --- |
| `PROBE_URL` | `https://connectivitycheck.gstatic.com/generate_204` | Independent endpoint the router can reach when internet access is healthy |
| `PROBE_ATTEMPTS` | `3` | One to three probe attempts |
| `PROBE_DELAY` | `2` | Zero to five seconds between attempts |
| `LOCK_DIR` | `/tmp/openwrt-connectivity-monitor.lock` | Local directory used to avoid overlapping checks |

The exit codes are 0 for a healthy probe, 1 for unavailable upstream access, 2 for a configuration or dependency error and 3 when another check holds the lock. The monitor exits after bounded retries. When it cannot confirm upstream access, check the router link or complete the authorized portal sign-in in a browser, then run the check again. It performs no sign-in, session changes or router reconfiguration.

## Tests

```sh
python3 monitor/test_monitor.py
```

The tests use disposable local HTTP endpoints. They cover the expected 204 response, a retry, an unexpected 200 response, a redirect with no follow, the lock and rejection of a non-HTTP URL. The tests verify monitor behavior. The [project report](../docs/engineering-report.pdf) covers the original router deployment.

[Public case study](https://matthewsakhno.com/automating-captive-portal-reauthentication-student-residence-networks/)
