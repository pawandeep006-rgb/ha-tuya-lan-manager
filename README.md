<h1><img src="custom_components/tuya_lan_manager/brand/icon.png" alt="" height="44" align="top"> Tuya LAN Manager</h1>

Control your Tuya / Smart Life devices from Home Assistant **over your own network** instead of through the Tuya cloud. Your entity IDs stay the same, so automations and dashboards don't have to change.

![Tuya LAN Manager panel](docs/images/panel.png)

> **This is a fork** of [dverleysen/tuya_lan_manager](https://github.com/dverleysen/tuya_lan_manager) (MIT). It adds:
> - **Fans** (fan regulators): on/off and speed 1..N mapped to a Home Assistant percentage.
> - **Automatic IP-change recovery**: when a device announces a new LAN IP, its local connection is restarted on that IP, so no DHCP reservation is needed.
> - **Standalone setup**: the core Tuya integration is optional; the integration's own Smart Life login provides local keys, cloud state and cloud command fallback.
> - **Migration from tuya_local**: existing `tuya_local` entity IDs, names, labels and history are taken over, so scenes, automations and dashboards keep working.
> - **WiFi door locks** (Tuya category `ms`): doorbell and unlock events, alarm/alert, battery and hijack entities via cloud push, so they also work while the battery lock sleeps.
>
> Not to be confused with [tuya-local](https://github.com/make-all/tuya-local). The device list and local keys come from its own Smart Life login.

---

## Why

With the standard Tuya integration, every command goes from Home Assistant to the Tuya cloud and back down to the device. When the cloud is slow, rate-limited, or the token has expired, automations still run, but the devices simply don't react.

Most Tuya Wi-Fi devices also accept commands directly on TCP port 6668 of your LAN. They only need four things for that:

| What | Where it comes from |
|---|---|
| **Device ID** | Tuya cloud (via your Smart Life login) |
| **Local key**: the AES key for the LAN protocol | Tuya cloud. Created when you pair the device in the app |
| **LAN IP address** | The device's own UDP broadcasts on your LAN, or a network scan |
| **Protocol version** (3.1 / 3.3 / 3.4 / 3.5) | Detected automatically |

Tuya LAN Manager collects these four for every device and then talks to the device locally.

### Do I still need the cloud?

**To pair devices and fetch their keys, yes.** Pair devices in the Smart Life / Tuya app as usual. The app and cloud create the local key, and this integration reads it with its own Smart Life login (QR code, the same way the core Tuya integration logs in). You don't need a Tuya IoT developer account.

**For day-to-day control, no.** Once a device is under local control, on/off, brightness, colour and power readings go over the LAN, with typical response times of 0.2–0.4 s. The cloud is used only as a fallback when the local link is down.

> ⚠️ **Current limitation:** Home Assistant still needs to reach the Tuya cloud **when it starts**, to load the keys. See the [Roadmap](#roadmap).

---

## Requirements

- Home Assistant 2026.8 or newer. Tested on 2026.12.
- A Smart Life / Tuya Smart app account with your devices, and the app on your phone to scan a QR code during setup.
- The core **Tuya** integration is **optional**: if it is present, its entity IDs are taken over; if you use `tuya_local` instead, those entity IDs are taken over first. Without either integration, Tuya LAN Manager creates and owns the entities itself.
- Home Assistant and the Tuya devices on the same LAN / subnet, or reachable by IP when they are in another VLAN.
- No DHCP reservation is required: IP changes announced by the devices are followed automatically. **Scan LAN** / **Deep scan** or setting the IP by hand remain available as fallbacks.

---

## Installation

<!-- ha-marketplace:exclude-start -->
### Option A: Marketplace (Home Assistant 2026.11 or newer)

Since 2026.11, HACS is built into Home Assistant as the **Marketplace**.

1. **Settings → Marketplace → Add from link**, and enter `https://github.com/pawandeep006-rgb/ha-tuya-lan-manager`.
   The first time, the Marketplace asks you to connect GitHub (device sign-in; it only reads public information).
2. Open **Tuya LAN Manager** → **Download**.
3. **Restart Home Assistant.**

This fork is installed via the link above (or as a HACS custom repository below); it is not in the default Marketplace list.

### Option B: HACS (Home Assistant before 2026.11)

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/pawandeep006-rgb/ha-tuya-lan-manager`, category **Integration**.
2. Search for **Tuya LAN Manager** → **Download**.
3. **Restart Home Assistant.**

### Option C: Manual

1. Copy `custom_components/tuya_lan_manager` into `/config/custom_components/`.
2. **Restart Home Assistant.**

<!-- ha-marketplace:exclude-end -->
### Add the integration

1. **Settings → Devices & services → Add integration → Tuya LAN Manager.**
2. Enter your Smart Life **user code**: in the app, Me → Settings (gear) → Account and Security → User Code.
3. Scan the QR code with the Smart Life app (Me → scan icon top right), confirm in the app and press **Submit**.
4. Done. Only one instance is allowed.

> **Upgrading from 0.5.x?** Earlier versions could read the keys from the core Tuya integration. That option is gone: after the update Home Assistant shows **Tuya LAN Manager: re-authentication required**. Press **Reconfigure**, enter your user code and scan the QR code. Your devices, entity IDs, names, areas and history are kept.

### What happens during installation

Installing is **read-only**. Nothing changes on your devices or your existing entities until you press **Use local control** for a device.

- The integration reads the device list, local keys and datapoint definitions from the Tuya cloud with its own login, and keeps a live connection for device status (used while a device's LAN link is down).
- It starts listening for Tuya LAN broadcasts on UDP ports 6666, 6667 and 7000 to learn each device's IP address and protocol version.
- A **Tuya LAN Manager** item appears in the sidebar. It is visible to administrators only.
- No entities are created yet, and your Tuya cloud entities keep working exactly as before.

---

## After installation: the panel

Open **Tuya LAN Manager** in the sidebar. You get one row per Tuya device. On a phone, each row is shown as a card.

<p align="center"><img src="docs/images/mobile.png" alt="The panel on a phone" width="300"></p>

| Column | Meaning |
|---|---|
| Device | Name, product and Tuya category. Click ▸ for details (datapoints, cloud vs. local values, last test). |
| Cloud | Online / offline according to the Tuya cloud |
| Device ID | Click to copy |
| Local key | Masked. 👁 reveals it, ⧉ copies it |
| LAN IP | Found automatically. ✎ sets it by hand |
| Protocol | 3.1 / 3.3 / 3.4 / 3.5 |
| Local | ✔ reachable locally · ● IP found, not tested · ✖ error · ? not seen · 🔋 sleeping battery device |
| Control | **Use local control** / **Back to cloud**, connection status, **Test without cloud** |

**Getting started card.** Shows the four steps (load from cloud → find on LAN → test → local control), each with its live status and the button for that step. It includes **All local**, which switches every device that answers locally in one go. The card hides itself when every reachable device is local, and comes back when a new device needs attention. ✕ hides it until something changes.

**? (Help).** Explains how it works, what each symbol means and what to do in common situations (new device, re-paired device, new IP, device not found).

![Help dialog](docs/images/help.png)

Click ▸ next to a device for its details: the last local test, and every datapoint with its cloud value and local value.

![Device details](docs/images/detail.png)

Toolbar:

- **Refresh cloud**: reloads names, keys and datapoints from the Tuya cloud. Use it after pairing a new device or re-pairing an old one.
- **Scan LAN**: listens about 12 s for device broadcasts, and also asks v3.5 devices to announce themselves.
- **Deep scan**: for devices that don't broadcast. It sweeps your subnet for TCP port 6668 and matches the local keys to the IPs it finds. It takes up to a minute.
- **Test all**: reads every device's status locally with its key, without using the cloud.
- **Export JSON**: a `devices.json` in tinytuya style (id, key, ip, version, datapoints), usable with tinytuya, tuya-local or localtuya. ⚠️ It contains your keys.

While a scan or test runs, a progress card shows what is happening. For a deep scan, that's the number of addresses checked and the keys tried:

![Deep scan progress](docs/images/progress.png)

---

## Step by step

### Devices that are already paired

1. **Refresh cloud**. Every device appears with its local key.
2. **Scan LAN**. Then use **Deep scan** for devices that are still missing an IP.
3. **Test all**. Devices that answer get ✔ *Local OK*.
4. For each ✔ device, press **Use local control** and confirm.
   - The integration reloads (a few seconds) and the device switches to local.
5. Optionally press **Test without cloud**. It switches the device off and back on (or on and back off) over the LAN only, and succeeds only when the device itself confirms both changes.
   - ⚠️ Whatever is plugged into a socket briefly loses power.

![Test without cloud](docs/images/swtest.png)

### New devices

1. Pair the device in the **Smart Life / Tuya app** as usual.
2. In Tuya LAN Manager: **Refresh cloud → Scan LAN → Test → Use local control**, as above. The core **Tuya** integration does not need to be loaded.

### When you re-pair a device or it gets a new IP

- **Re-paired in the app?** The local key has changed. Press **Refresh cloud**, then test again.
- **New IP address?** Followed automatically from the device's UDP broadcasts: the local connection is restarted on the new IP. If a device doesn't broadcast, run **Scan LAN** / **Deep scan** or set the IP with ✎.

---

## What "Use local control" changes

| | Before | After |
|---|---|---|
| `switch.power_plug_001` | Tuya cloud entity | **Local entity**, same entity ID, name, icon, area and aliases |
| Cloud entity | `switch.power_plug_001` | Renamed to `switch.power_plug_001_cloud`, **disabled**, label **Tuya Cloud** |
| Label | – | **Tuya Local** on the local entities |
| Extra entity | – | `binary_sensor.<device>_local_connection` (diagnostic) |
| Display name | "Switch" (entity name only, in the automation editor since HA 2026.11) | The main switch of a device with **one** switch (relay, single plug) and lights are named after the device, e.g. "Terrace lights". Power strips keep "Socket 1"… A name you set yourself always wins. |

Local entities have these attributes (Settings → Entities → the entity → ⋮ → Details):

<p align="center"><img src="docs/images/attributes.png" alt="Attributes of a local entity" width="420"></p>

| Attribute | Values |
|---|---|
| `connection` | `local` · `cloud_fallback` · `offline` |
| `local_ip` / `protocol_version` | Where and how the device is reached |
| `tuya_device_id` / `tuya_dp` | Tuya device ID and datapoint number |

How it behaves:

- **Push, not polling.** The integration keeps one persistent connection per device, so state changes, including those made with the physical button or the app, arrive immediately.
- **Fallback.** If the LAN link drops, state is read from the cloud and commands go through the cloud until the link is back. It reconnects automatically.
- **History stays where it was.** Charts, logbook and long-term statistics (including the Energy dashboard) stay on the entity ID, both when a device goes local and when it goes back to the cloud.
- **Back to cloud** undoes everything. The original cloud entity gets its entity ID back and is enabled again.

### Recognising local entities: the labels

Every entity that runs locally carries the label **Tuya Local**. The label shows up anywhere Home Assistant shows labels:

- **Settings → Entities**: in the *Labels* column. Use the **Labels filter → Tuya Local** to list everything that runs locally.
- **The entity's settings dialog** (click the entity → ⚙): under *Labels*.
- **Automations and scripts**: you can target `label_id: tuya_local` to act on all local Tuya entities at once.

![Entities filtered on the Tuya Local label](docs/images/labels.png)

The disabled cloud counterparts carry the label **Tuya Cloud**. With these two labels you can see at a glance which devices run locally and which still go through the cloud. **Back to cloud** removes the label again.

### Supported device types

| Type | Entities |
|---|---|
| Switches, relays, plugs, power strips (each socket separately) | `switch` |
| Energy-monitoring plugs | `sensor` for power (W), current (A), voltage (V) and energy (kWh, for the Energy dashboard) |
| Child lock | `switch` (configuration) |
| Fan regulators and fans | `fan`: on/off and speed (device range 1..N shown as N speed steps, e.g. 20%, 40%, ... 100%) |
| Lights and LED strips (old v1 and new v2 datapoint formats) | `light`: on/off, brightness, colour temperature, colour |
| WiFi door locks (category `ms`) | `event` for doorbell and unlock method, `sensor` for alert/battery, `binary_sensor` for hijack |
| Lock remote unlock | Not supported: Tuya WiFi locks have no writable lock/unlock datapoint; remote unlock stays in the app (request/approval flow) |

Other types are listed in the panel but show *Not supported yet*. Battery-powered sensors, such as Wi-Fi temperature and humidity sensors, sleep almost all the time and are rarely reachable locally.

---

## Removing

Not happy with it? Removing the integration puts everything back the way it was.

1. Settings → Devices & services → Tuya LAN Manager → ⋮ → **Delete**.
2. Optionally uninstall it in the Marketplace (Settings → Marketplace → **Installed**) or in HACS, or delete `custom_components/tuya_lan_manager`, and restart.

What **Delete** does automatically:

- Every local entity is removed, and its entity ID goes back to the original Tuya cloud entity. That entity is enabled again, with its name, icon, area and labels, and with its full history and statistics.
- The labels **Tuya Local** and **Tuya Cloud** are deleted if this integration created them (a label you made yourself with that name is left alone), and so is the integration's stored data (IPs, test results).
- The Tuya integration is reloaded, so the cloud entities work again straight away.

Your automations, scripts and dashboards keep working, because they still refer to the same entity IDs. Your devices themselves are never changed, since nothing is written to them other than normal on/off commands.

> ⚠️ This only works when you **Delete the integration in Home Assistant**. If you only delete the `custom_components/tuya_lan_manager` folder, nothing gets cleaned up. In that case, press **Back to cloud** for every device first, or re-enable the `…_cloud` entities by hand in Settings → Entities.

### Starting over

To test from scratch: **Delete** the integration as above, then add it again (Settings → Devices & services → Add integration → Tuya LAN Manager). You start with a clean slate: every device is on the cloud integration again, and the panel guides you through the four steps.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Device has no LAN IP | It doesn't broadcast, or it's in another VLAN. Try **Deep scan**, or set the IP with ✎. |
| Test fails with `Err 914` or a decrypt error | Wrong key or version. Usually the device was re-paired: press **Refresh cloud**. |
| Test fails with "TCP port 6668 not reachable" | The device is offline, the IP is wrong, or another app (e.g. Smart Life on a phone on the LAN) holds the only local connection. |
| Panel warns that a UDP port is in use | Another local Tuya integration (localtuya, tuya-local) is listening. Discovery may miss devices; use Deep scan or manual IPs. |
| `connection: cloud_fallback` | The LAN link is down. Check `binary_sensor.<device>_local_connection` and its `last_error` attribute. |
| Light colour or brightness "doesn't stick" | Often another automation, such as Adaptive Lighting, changes it right after your command. |

Diagnostics (Settings → Devices & services → Tuya LAN Manager → ⋮ → Download diagnostics) redact local keys and tokens.

---

## Security

- The local key gives full control of a device on your LAN. The panel masks it, and only administrators can open the panel.
- **Export JSON** contains every key. Treat it like a password file.

---

## Roadmap

- **Start without the cloud**: store keys, IPs and datapoint maps locally, so Home Assistant starts and controls devices even with no internet.
- **Automatic key refresh** when a device is re-paired and the old key stops working.
- **New-device notifications** with a one-click "use local control", an optional "new devices local automatically" setting, and an "all local" button.
- **Repairs** when a device stays on cloud fallback.
- More datapoints and device types: power-on behaviour, light scenes, timers, covers, thermostats.

---

## Languages

The panel and the setup dialog follow your Home Assistant language. English and Dutch are included, with English as the fallback. To add a language:

1. Copy the `en` block in the `I18N` object at the top of `frontend/tuya-lan-manager-panel.js`.
2. Add a `translations/<lang>.json`.
3. Open a pull request.

## License

MIT — original work Copyright (c) 2026 dverleysen; fork changes Copyright (c) 2026 pawandeep006-rgb. See [LICENSE](LICENSE).
