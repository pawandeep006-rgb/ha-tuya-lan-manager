// Tuya LAN Manager panel – plain web component, no build step.
const DOMAIN = "tuya_lan_manager";

// ---------------------------------------------------------------------------
// Translations. English is the fallback; the language follows Home Assistant.
// ---------------------------------------------------------------------------
const I18N = {
  en: {
    title: "Tuya LAN Manager",
    btn_refresh: "Refresh cloud",
    btn_scan: "Scan LAN",
    btn_deep: "Deep scan",
    lc_on: "Local control",
    lc_off: "Use local control",
    lc_stop: "Back to cloud",
    lc_unsupported: "Not supported yet for this device type",
    btn_swtest: "Test without cloud",
    swtest_tip: "Switches the device briefly off and on again over the LAN only, and checks that the device itself confirms it",
    swtest_confirm: "{name} will be switched {first} and back {second} after 2 seconds, via the LAN only.\n\nAnything connected to it will briefly lose (or get) power. Continue?",
    swtest_ok: "{name} switched {first} and back {second} without the cloud: the device confirmed in {ms1} ms and {ms2} ms.",
    swtest_fail: "Local test of {name} failed: {e}",
    swtest_e_not_connected: "no local connection right now",
    swtest_e_no_confirm: "the device did not confirm the change on the LAN",
    swtest_e_no_switch: "this device has no on/off switch to test",
    swtest_e_no_state: "the current on/off state is not known yet",
    swtest_e_not_local: "the device is not under local control",
    st_on: "on",
    st_off: "off",
    lc_no_ip: "Find the device on the LAN first (scan or deep scan)",
    lc_cloud_push: "Cloud push: state and events come from the Tuya cloud, so it also works while the lock sleeps",
    lc_confirm_on:
      "Control {name} locally?\n\nThe local entities take over the existing entity IDs ({n} entities), so automations and dashboards keep working. The cloud entities are renamed to …_cloud, disabled and labelled 'Tuya Cloud'.",
    lc_confirm_off: "Give {name} back to the cloud integration? The original entity IDs return to the Tuya integration.",
    lc_connected: "connected locally",
    lc_fallback: "local link down – cloud fallback",
    lc_pending: "starting…",
    lc_done_on: "{name} is now controlled locally. Entities: {ids}",
    lc_done_off: "{name} is back on the cloud.",
    col_control: "Control",
    btn_probe_all: "Test all",
    btn_export: "Export JSON",
    btn_probe: "Test locally",
    tip_reveal: "Show/hide",
    tip_copy: "Copy",
    tip_ip: "Set IP manually",
    col_device: "Device",
    col_cloud: "Cloud",
    col_id: "Device ID",
    col_key: "Local key",
    col_ip: "LAN IP",
    col_version: "Protocol",
    col_local: "Local",
    st_ok: "Local OK",
    st_error: "Test failed",
    st_found: "IP found, not tested yet",
    st_sleepy: "Battery/sleeping – rarely local",
    st_sub: "Sub-device (via gateway)",
    st_unknown: "Not seen on LAN",
    sum_devices: "devices",
    sum_ok: "local OK",
    sum_found: "IP found",
    sum_error: "failed",
    sum_unknown: "not seen",
    sum_sleepy: "sleeping",
    sum_source: "source",
    src_qr: "own login",
    src_tuya: "Tuya integration",
    sum_broadcasts: "broadcasts seen",
    online: "online",
    offline: "offline",
    manual: "manual",
    seen: "seen {ago}",
    ago_s: "{n}s ago",
    ago_m: "{n} min ago",
    ago_h: "{n} h ago",
    ago_d: "{n} d ago",
    search: "Search name, ID, IP…",
    f_all: "All",
    f_ok: "Local OK",
    f_problems: "Problems",
    no_devices: "No devices.",
    foot: "Local keys change when you re-pair a device in the app. Refresh the cloud data when that happens.",
    port_warn:
      "UDP ports in use: {ports}. Is localtuya or tuya-local already running? Discovery is limited then; you can enter IPs manually.",
    msg_loading: "Loading…",
    msg_refreshing: "Refreshing cloud data…",
    msg_error: "Error: {e}",
    msg_scanning: "Scanning LAN (12 s)… devices broadcast every ~5 s.",
    msg_scan_error: "Scan error: {e}",
    msg_deep_running:
      "Deep scan: searching {nets} for open Tuya ports and trying the local keys of devices without a working connection. This can take a few minutes…",
    msg_deep_done:
      "Deep scan done in {s}s: {open} open Tuya ports, {unclaimed} not yet linked, {found} newly found{names}.",
    msg_deep_unmatched: " Open ports without a matching key: {ips}.",
    deep_tip: "For devices that don't announce themselves: sweeps the subnet for TCP 6668 and matches local keys",
    msg_probe_ok: "Test {name}: OK (v{version}, {ms} ms)",
    msg_probe_fail: "Test {name}: {error}",
    msg_probe_error: "Test error: {e}",
    msg_testing: "Testing: {name} ({i}/{n})",
    pg_refresh: "Refreshing cloud data",
    pg_load: "Loading devices",
    pg_scan: "Scanning the LAN",
    pg_scan_detail: "Listening for device broadcasts · {s} s left",
    pg_deep: "Deep scan",
    pg_deep_start: "Preparing…",
    pg_deep_sweep: "Step 1/2 · checking {done} of {total} addresses for Tuya port 6668 · {open} found",
    pg_deep_match: "Step 2/2 · trying local keys on {done} of {total} open ports · {found} matched",
    pg_test: "Testing devices locally",
    pg_test_detail: "{name} · {i} of {n}",
    dismiss: "Dismiss",
    help: "Help",
    help_close: "Close",
    gs_title: "Getting started",
    gs_intro: "Four steps to move your Tuya devices from the cloud to your own network.",
    gs_hide: "Hide",
    gs_done_all: "All reachable devices are controlled locally.",
    gs1_t: "Load devices from the Tuya cloud",
    gs1_d: "{n} devices, {keys} with a local key",
    gs1_d0: "No devices loaded yet",
    gs2_t: "Find the devices on your LAN",
    gs2_d: "{ip} of {n} devices have a LAN IP",
    gs2_dmiss: "{ip} of {n} devices have a LAN IP · {miss} online in the cloud but not found: try Deep scan",
    gs3_t: "Test local access",
    gs3_d: "{ok} answer locally · {err} failed · {untested} not tested yet",
    gs4_t: "Switch to local control",
    gs4_d: "{local} devices local · {todo} ready to switch",
    gs4_btn: "All local ({n})",
    gs_all_title: "Switch {n} devices to local control",
    gs_all_text: "These devices answer locally and will take over their existing entity IDs:\n\n{names}\n\nThe cloud entities are kept but disabled. You can undo this per device with Back to cloud.",
    gs_all_ok: "Switch {n} to local",
    pg_all_local: "Switching {n} devices to local control",
    msg_all_local: "{n} devices are now controlled locally.",
    msg_done: "Done: {ok} of {n} tested devices answer locally.",
    prompt_ip: "LAN IP for {name}. Leave empty to use the address found by the scan.",
    dlg_ip_title: "Set LAN IP",
    dlg_ip_ph: "automatic",
    dlg_ip_bad: "That is not a valid IPv4 address.",
    dlg_cancel: "Cancel",
    dlg_save: "Save",
    msg_export: "The export contains local keys – keep the file safe.",
    msg_export_error: "Export error: {e}",
    msg_copied: "{what} copied.",
    msg_copy_denied: "Copying is not allowed by the browser.",
    what_key: "Local key",
    what_id: "Device ID",
    d_last_test: "Last test:",
    d_version: "version {v}, {ms} ms",
    d_not_tested: "not tested yet",
    d_cloud_ip: "Cloud IP (public):",
    d_product: "Product ID:",
    d_support_local: "Tuya reports local support:",
    yes: "yes",
    no_unknown: "no/unknown",
    d_node: "Node ID:",
    d_via_gw: "(controlled via gateway)",
    d_dp: "DP",
    d_code: "Code",
    d_type: "Type",
    d_cloud_val: "Cloud value",
    d_local_val: "Local value",
    d_no_mapping: "No DP mapping received from the cloud. After a successful local test you see the raw DPs: {dps}",
  },
  nl: {
    title: "Tuya LAN Manager",
    btn_refresh: "Vernieuw cloud",
    btn_scan: "Scan LAN",
    btn_deep: "Diepe scan",
    lc_on: "Lokaal bediend",
    lc_off: "Lokaal bedienen",
    lc_stop: "Terug naar cloud",
    lc_unsupported: "Nog niet ondersteund voor dit soort toestel",
    btn_swtest: "Test zonder cloud",
    swtest_tip: "Schakelt het toestel kort uit en weer aan, enkel via het LAN, en controleert dat het toestel dat zelf bevestigt",
    swtest_confirm: "{name} wordt {first} geschakeld en na 2 seconden weer {second}, enkel via het LAN.\n\nWat erop aangesloten is, verliest (of krijgt) dus even stroom. Doorgaan?",
    swtest_ok: "{name} {first} en weer {second} geschakeld zonder cloud: het toestel bevestigde in {ms1} ms en {ms2} ms.",
    swtest_fail: "Lokale test van {name} mislukt: {e}",
    swtest_e_not_connected: "er is nu geen lokale verbinding",
    swtest_e_no_confirm: "het toestel bevestigde de wijziging niet via het LAN",
    swtest_e_no_switch: "dit toestel heeft geen aan/uit-schakelaar om te testen",
    swtest_e_no_state: "de huidige aan/uit-stand is nog niet gekend",
    swtest_e_not_local: "het toestel staat niet onder lokale bediening",
    st_on: "aan",
    st_off: "uit",
    lc_no_ip: "Zoek het apparaat eerst op het LAN (scan of diepe scan)",
    lc_cloud_push: "Cloud push: status en events komen van de Tuya-cloud, dus het werkt ook terwijl het slot slaapt",
    lc_confirm_on:
      "{name} lokaal bedienen?\n\nDe lokale entities nemen de bestaande entity-ID's over ({n} entities), dus automatisaties en dashboards blijven werken. De cloud-entities worden hernoemd naar …_cloud, uitgeschakeld en krijgen het label 'Tuya Cloud'.",
    lc_confirm_off: "{name} teruggeven aan de cloud-integratie? De originele entity-ID's gaan terug naar de Tuya-integratie.",
    lc_connected: "lokaal verbonden",
    lc_fallback: "lokale verbinding weg – cloud als terugval",
    lc_pending: "opstarten…",
    lc_done_on: "{name} wordt nu lokaal bediend. Entities: {ids}",
    lc_done_off: "{name} draait weer via de cloud.",
    col_control: "Bediening",
    btn_probe_all: "Test alles",
    btn_export: "Exporteer JSON",
    btn_probe: "Test lokaal",
    tip_reveal: "Toon/verberg",
    tip_copy: "Kopieer",
    tip_ip: "IP manueel instellen",
    col_device: "Apparaat",
    col_cloud: "Cloud",
    col_id: "Device ID",
    col_key: "Local key",
    col_ip: "LAN-IP",
    col_version: "Protocol",
    col_local: "Lokaal",
    st_ok: "Lokaal OK",
    st_error: "Test mislukt",
    st_found: "IP gevonden, nog niet getest",
    st_sleepy: "Batterij/slapend – zelden lokaal",
    st_sub: "Sub-device (via gateway)",
    st_unknown: "Niet gezien op LAN",
    sum_devices: "apparaten",
    sum_ok: "lokaal OK",
    sum_found: "IP gevonden",
    sum_error: "mislukt",
    sum_unknown: "niet gezien",
    sum_sleepy: "slapend",
    sum_source: "bron",
    src_qr: "eigen login",
    src_tuya: "Tuya-integratie",
    sum_broadcasts: "broadcasts gezien",
    online: "online",
    offline: "offline",
    manual: "manueel",
    seen: "gezien {ago}",
    ago_s: "{n}s geleden",
    ago_m: "{n} min geleden",
    ago_h: "{n} u geleden",
    ago_d: "{n} d geleden",
    search: "Zoek naam, ID, IP…",
    f_all: "Alles",
    f_ok: "Lokaal OK",
    f_problems: "Problemen",
    no_devices: "Geen apparaten.",
    foot: "Local keys veranderen wanneer je een apparaat opnieuw koppelt in de app. Vernieuw dan de cloudgegevens.",
    port_warn:
      "UDP-poorten bezet: {ports}. Draait localtuya of tuya-local al? Discovery werkt dan beperkt; je kan IP's manueel invullen.",
    msg_loading: "Laden…",
    msg_refreshing: "Cloudgegevens vernieuwen…",
    msg_error: "Fout: {e}",
    msg_scanning: "LAN scannen (12 s)… apparaten sturen elke ~5 s een broadcast.",
    msg_scan_error: "Scan fout: {e}",
    msg_deep_running:
      "Diepe scan: {nets} doorzoeken op open Tuya-poorten en de local keys proberen van apparaten zonder werkende verbinding. Dit kan enkele minuten duren…",
    msg_deep_done:
      "Diepe scan klaar in {s}s: {open} open Tuya-poorten, {unclaimed} nog niet gekoppeld, {found} nieuw gevonden{names}.",
    msg_deep_unmatched: " Open poorten zonder passende key: {ips}.",
    deep_tip: "Voor apparaten die zich niet aankondigen: doorzoekt het subnet op TCP 6668 en koppelt local keys",
    msg_probe_ok: "Test {name}: OK (v{version}, {ms} ms)",
    msg_probe_fail: "Test {name}: {error}",
    msg_probe_error: "Test fout: {e}",
    msg_testing: "Testen: {name} ({i}/{n})",
    pg_refresh: "Cloudgegevens vernieuwen",
    pg_load: "Apparaten laden",
    pg_scan: "LAN scannen",
    pg_scan_detail: "Luisteren naar broadcasts van apparaten · nog {s} s",
    pg_deep: "Diepe scan",
    pg_deep_start: "Voorbereiden…",
    pg_deep_sweep: "Stap 1/2 · {done} van {total} adressen gecontroleerd op Tuya-poort 6668 · {open} gevonden",
    pg_deep_match: "Stap 2/2 · local keys proberen op {done} van {total} open poorten · {found} gekoppeld",
    pg_test: "Apparaten lokaal testen",
    pg_test_detail: "{name} · {i} van {n}",
    dismiss: "Sluiten",
    help: "Help",
    help_close: "Sluiten",
    gs_title: "Aan de slag",
    gs_intro: "Vier stappen om je Tuya-toestellen van de cloud naar je eigen netwerk te brengen.",
    gs_hide: "Verbergen",
    gs_done_all: "Alle bereikbare toestellen worden lokaal bediend.",
    gs1_t: "Toestellen laden uit de Tuya-cloud",
    gs1_d: "{n} toestellen, {keys} met een local key",
    gs1_d0: "Nog geen toestellen geladen",
    gs2_t: "Toestellen vinden op je LAN",
    gs2_d: "{ip} van {n} toestellen hebben een LAN-IP",
    gs2_dmiss: "{ip} van {n} toestellen hebben een LAN-IP · {miss} online in de cloud maar niet gevonden: probeer Diepe scan",
    gs3_t: "Lokale toegang testen",
    gs3_d: "{ok} antwoorden lokaal · {err} mislukt · {untested} nog niet getest",
    gs4_t: "Overschakelen naar lokale bediening",
    gs4_d: "{local} toestellen lokaal · {todo} klaar om over te schakelen",
    gs4_btn: "Alles lokaal ({n})",
    gs_all_title: "{n} toestellen lokaal bedienen",
    gs_all_text: "Deze toestellen antwoorden lokaal en nemen hun bestaande entity-ID's over:\n\n{names}\n\nDe cloud-entities blijven bestaan, maar worden uitgeschakeld. Per toestel maak je dit ongedaan met Terug naar cloud.",
    gs_all_ok: "{n} lokaal zetten",
    pg_all_local: "{n} toestellen overschakelen naar lokale bediening",
    msg_all_local: "{n} toestellen worden nu lokaal bediend.",
    msg_done: "Klaar: {ok} van {n} geteste apparaten antwoorden lokaal.",
    prompt_ip: "LAN-IP voor {name}. Laat leeg om het adres uit de scan te gebruiken.",
    dlg_ip_title: "LAN-IP instellen",
    dlg_ip_ph: "automatisch",
    dlg_ip_bad: "Dat is geen geldig IPv4-adres.",
    dlg_cancel: "Annuleren",
    dlg_save: "Opslaan",
    msg_export: "Export bevat local keys – bewaar het bestand veilig.",
    msg_export_error: "Export fout: {e}",
    msg_copied: "{what} gekopieerd.",
    msg_copy_denied: "Kopiëren niet toegestaan door de browser.",
    what_key: "Local key",
    what_id: "Device ID",
    d_last_test: "Laatste test:",
    d_version: "versie {v}, {ms} ms",
    d_not_tested: "nog niet getest",
    d_cloud_ip: "Cloud-IP (publiek):",
    d_product: "Product ID:",
    d_support_local: "Tuya meldt lokale ondersteuning:",
    yes: "ja",
    no_unknown: "nee/onbekend",
    d_node: "Node ID:",
    d_via_gw: "(bediening via gateway)",
    d_dp: "DP",
    d_code: "Code",
    d_type: "Type",
    d_cloud_val: "Cloud-waarde",
    d_local_val: "Lokale waarde",
    d_no_mapping: "Geen DP-mapping van de cloud ontvangen. Na een geslaagde lokale test zie je de ruwe DP's: {dps}",
  },
};

/* Help content. Each section: title, optional paragraphs (p), optional term list (dl: [term, text]). */
const HELP = {
  en: [
    {
      title: "How it works",
      p: [
        "Tuya devices normally get every command through the Tuya cloud. Most of them also accept commands directly on your network (TCP port 6668), if you know their local key.",
        "The cloud is only needed to pair devices in the Smart Life app and to fetch their local keys. Day-to-day control goes over your LAN, typically in 0.2–0.4 s.",
      ],
    },
    {
      title: "How to get started",
      dl: [
        ["1. Refresh cloud", "Loads your devices and their local keys from the Tuya cloud, with your Smart Life login."],
        ["2. Scan LAN", "Listens for device broadcasts to learn each IP address and protocol version. Use Deep scan for devices that don't broadcast."],
        ["3. Test", "Reads each device's status locally with its key. ✔ means it works without the cloud."],
        ["4. Use local control", "Per device, or with All local in the Getting started card."],
      ],
    },
    {
      title: "What Use local control changes",
      p: [
        "The local entities take over the existing entity IDs, names, icons, areas and aliases, so automations and dashboards keep working.",
        "Local entities get the label Tuya Local and the attribute connection (local, cloud_fallback or offline). The cloud entities are renamed to …_cloud, disabled and labelled Tuya Cloud.",
        "If the LAN link drops, the device falls back to the cloud until the link is back. Back to cloud undoes everything.",
      ],
    },
    {
      title: "What the symbols mean",
      dl: [
        ["✔ Local OK", "The device answered locally with its key."],
        ["● IP found", "The device was seen on the LAN but hasn't been tested yet."],
        ["✖ Failed", "Not reachable or the key doesn't match. Open the row (▸) for the error."],
        ["? Not seen", "No IP known. Try Deep scan, or set the IP with ✎."],
        ["🔋 Sleeping", "Battery devices sleep and are rarely reachable locally."],
        ["● connected locally", "Under local control, connection is up."],
        ["☁ cloud fallback", "Under local control, but the LAN link is down: the cloud is used meanwhile."],
      ],
    },
    {
      title: "Common situations",
      dl: [
        ["New device", "Pair it in the Smart Life app, then Refresh cloud → Scan LAN → Test → Use local control."],
        ["Device re-paired", "Its local key has changed: Refresh cloud, then test again."],
        ["Device got a new IP", "Run Scan LAN or set the IP with ✎. A DHCP reservation in your router avoids this."],
        ["Device not found", "Use Deep scan. If it is in another VLAN, set the IP by hand."],
        ["Test without cloud", "Switches a device off and on over the LAN only, as proof that local control works. Whatever is plugged in briefly loses power."],
        ["Removing the integration", "Press Back to cloud for every local device first."],
      ],
    },
  ],
  nl: [
    {
      title: "Hoe het werkt",
      p: [
        "Tuya-toestellen krijgen normaal elk commando via de Tuya-cloud. De meeste aanvaarden ook rechtstreeks commando's op je eigen netwerk (TCP-poort 6668), als je hun local key kent.",
        "De cloud is alleen nodig om toestellen te koppelen in de Smart Life-app en om hun local keys op te halen. Het dagelijks bedienen gebeurt via je LAN, meestal in 0,2–0,4 s.",
      ],
    },
    {
      title: "Hoe begin je",
      dl: [
        ["1. Vernieuw cloud", "Laadt je toestellen en hun local keys uit de Tuya-cloud, met je Smart Life-login."],
        ["2. Scan LAN", "Luistert naar broadcasts van toestellen om hun IP-adres en protocolversie te leren. Gebruik Diepe scan voor toestellen die geen broadcast sturen."],
        ["3. Testen", "Leest de status van elk toestel lokaal uit met zijn key. ✔ betekent dat het zonder cloud werkt."],
        ["4. Lokaal bedienen", "Per toestel, of met Alles lokaal in de kaart Aan de slag."],
      ],
    },
    {
      title: "Wat Lokaal bedienen verandert",
      p: [
        "De lokale entities nemen de bestaande entity-ID's, namen, iconen, ruimtes en aliassen over. Automatiseringen en dashboards blijven dus werken.",
        "Lokale entities krijgen het label Tuya Local en het attribuut connection (local, cloud_fallback of offline). De cloud-entities worden hernoemd naar …_cloud, uitgeschakeld en krijgen het label Tuya Cloud.",
        "Valt de LAN-verbinding weg, dan gebruikt het toestel de cloud tot de verbinding terug is. Terug naar cloud maakt alles ongedaan.",
      ],
    },
    {
      title: "Wat de symbolen betekenen",
      dl: [
        ["✔ Lokaal OK", "Het toestel antwoordde lokaal met zijn key."],
        ["● IP gevonden", "Het toestel is gezien op het LAN, maar nog niet getest."],
        ["✖ Mislukt", "Niet bereikbaar of de key klopt niet. Open de rij (▸) voor de foutmelding."],
        ["? Niet gezien", "Geen IP gekend. Probeer Diepe scan, of vul het IP in met ✎."],
        ["🔋 Slapend", "Toestellen op batterij slapen en zijn zelden lokaal bereikbaar."],
        ["● lokaal verbonden", "Onder lokale bediening, de verbinding staat."],
        ["☁ cloud als terugval", "Onder lokale bediening, maar de LAN-verbinding is weg: intussen wordt de cloud gebruikt."],
      ],
    },
    {
      title: "Veelvoorkomende situaties",
      dl: [
        ["Nieuw toestel", "Koppel het in de Smart Life-app, daarna Vernieuw cloud → Scan LAN → Testen → Lokaal bedienen."],
        ["Toestel opnieuw gekoppeld", "De local key is veranderd: Vernieuw cloud en test opnieuw."],
        ["Toestel kreeg een nieuw IP", "Doe Scan LAN of vul het IP in met ✎. Een vast IP (DHCP-reservatie) in je router voorkomt dit."],
        ["Toestel niet gevonden", "Gebruik Diepe scan. Zit het in een ander VLAN, vul het IP dan zelf in."],
        ["Test zonder cloud", "Schakelt een toestel uit en weer aan, enkel via het LAN, als bewijs dat lokale bediening werkt. Wat erop aangesloten is, verliest even stroom."],
        ["Integratie verwijderen", "Druk eerst bij elk lokaal toestel op Terug naar cloud."],
      ],
    },
  ],
};

const STATE_ICON = {
  ok: ["✔", "ok"],
  error: ["✖", "err"],
  found: ["●", "found"],
  sleepy: ["🔋", "muted"],
  sub: ["⛓", "muted"],
  unknown: ["?", "warn"],
};

const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

class TuyaLanManagerPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._devices = [];
    this._status = null;
    this._filter = "all";
    this._search = "";
    this._revealed = new Set();
    this._expanded = new Set();
    this._busy = new Set();
    this._message = "";
    this._loaded = false;
    this._lang = "en";
    this._dlg = null;
    this._progress = null;
  }

  /* ---------- getting started ---------- */
  _gsSteps() {
    const devs = this._devices.filter((d) => !d.sub);
    const cand = devs.filter((d) => d.local_key && !d.local.sleepy);
    const withIp = cand.filter((d) => d.local.ip).length;
    const missing = cand.filter((d) => !d.local.ip && d.online).length;
    const ok = devs.filter((d) => d.local.state === "ok").length;
    const err = devs.filter((d) => d.local.state === "error" && !d.local.sleepy).length;
    const untested = devs.filter((d) => d.local.state === "found" && !d.local.sleepy).length;
    const local = devs.filter((d) => d.local.local_control).length;
    const ready = devs.filter((d) => d.local.state === "ok" && d.local.supported.length && !d.local.local_control);
    const keys = devs.filter((d) => d.local_key).length;
    const t = this._t.bind(this);
    return [
      {
        done: devs.length > 0 && keys > 0,
        title: t("gs1_t"),
        detail: devs.length ? t("gs1_d", { n: devs.length, keys }) : t("gs1_d0"),
        act: "refresh",
        btn: t("btn_refresh"),
      },
      {
        done: withIp > 0 && missing === 0,
        title: t("gs2_t"),
        detail: t(missing ? "gs2_dmiss" : "gs2_d", { ip: withIp, n: cand.length, miss: missing }),
        act: missing && withIp ? "deep" : "scan",
        btn: t(missing && withIp ? "btn_deep" : "btn_scan"),
      },
      {
        done: ok > 0 && untested === 0,
        title: t("gs3_t"),
        detail: t("gs3_d", { ok, err, untested }),
        act: "probe-all",
        btn: t("btn_probe_all"),
      },
      {
        done: local > 0 && ready.length === 0,
        title: t("gs4_t"),
        detail: t("gs4_d", { local, todo: ready.length }),
        act: "all-local",
        btn: t("gs4_btn", { n: ready.length }),
        ready,
      },
    ];
  }

  _gsSignature(steps) {
    return steps.map((s) => (s.done ? "1" : "0") + s.detail).join("|");
  }

  _gsHtml() {
    if (!this._status) return ""; // not loaded yet
    const steps = this._gsSteps();
    if (steps.every((s) => s.done)) return "";
    if (localStorage.getItem("tuya_lan_manager_gs_hidden") === this._gsSignature(steps)) return "";
    const t = this._t.bind(this);
    const current = steps.findIndex((s) => !s.done);
    const busy = !!this._progress;
    return `
      <section class="gs" aria-labelledby="gs-title">
        <div class="gs-head">
          <div>
            <h2 id="gs-title">${esc(t("gs_title"))}</h2>
            <div class="sub">${esc(t("gs_intro"))}</div>
          </div>
          <button class="link gs-help" data-act="help">${esc(t("help"))}</button>
          <button class="icon" data-act="gs-hide" title="${esc(t("gs_hide"))}" aria-label="${esc(t("gs_hide"))}">✕</button>
        </div>
        <ol class="gs-steps">
          ${steps
            .map(
              (s, i) => `
            <li class="${s.done ? "done" : i === current ? "current" : ""}">
              <span class="gs-num" aria-hidden="true">${s.done ? "✓" : i + 1}</span>
              <div class="gs-txt">
                <div class="gs-t">${esc(s.title)}</div>
                <div class="sub">${esc(s.detail)}</div>
              </div>
              ${
                s.done || (s.act === "all-local" && !s.ready.length)
                  ? ""
                  : `<button class="${i === current ? "primary" : ""}" data-act="${s.act}" ${busy ? "disabled" : ""}>${esc(s.btn)}</button>`
              }
            </li>`
            )
            .join("")}
        </ol>
      </section>`;
  }

  _gsHide() {
    localStorage.setItem("tuya_lan_manager_gs_hidden", this._gsSignature(this._gsSteps()));
    this._render();
  }

  async _allLocal() {
    const ready = this._gsSteps()[3].ready;
    if (!ready.length) return;
    const n = ready.length;
    const ok = await this._dialog({
      title: this._t("gs_all_title", { n }),
      html: this._t("gs_all_text", { n, names: "@@NAMES@@" })
        .split(/\n\s*\n/)
        .map((p) =>
          p.trim() === "@@NAMES@@"
            ? `<ul class="names">${ready.map((d) => `<li>${esc(d.name)}</li>`).join("")}</ul>`
            : `<p>${esc(p)}</p>`
        )
        .join(""),
      ok: this._t("gs_all_ok", { n }),
    });
    if (!ok) return;
    this._setMsg("");
    this._progressStart(this._t("pg_all_local", { n }), "", null);
    let err = null;
    try {
      await this._ws("local_control_many", { device_ids: ready.map((d) => d.id) });
      // the integration reloads once; give the local connections time to come up
      await new Promise((r) => setTimeout(r, 8000));
    } catch (e) {
      err = e;
    }
    this._progressEnd();
    await this._load(false);
    if (err) this._setMsg(this._t("msg_error", { e: this._err(err) }), true);
    else this._setMsg(this._t("msg_all_local", { n }), "success");
  }

  /* ---------- help ---------- */
  _help() {
    const sections = HELP[this._lang] || HELP.en;
    const html = sections
      .map(
        (s) => `
        <h3>${esc(s.title)}</h3>
        ${(s.p || []).map((p) => `<p>${esc(p)}</p>`).join("")}
        ${
          s.dl
            ? `<dl>${s.dl.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>`
            : ""
        }`
      )
      .join("");
    this._dialog({
      title: this._t("title") + " – " + this._t("help"),
      html: `<div class="help">${html}</div>`,
      ok: this._t("help_close"),
      cancel: false,
      wide: true,
    });
  }

  /* ---------- progress card ---------- */
  _progressStart(label, detail = "", value = null) {
    this._progress = { label, detail, value };
    this._render();
  }

  _progressUpdate(patch) {
    if (!this._progress) return;
    Object.assign(this._progress, patch);
    const box = this.shadowRoot.querySelector(".progress");
    if (!box) return this._render();
    const p = this._progress;
    box.querySelector(".pg-label").textContent = p.label;
    box.querySelector(".pg-detail").textContent = p.detail || "";
    box.querySelector(".pg-pct").textContent = p.value == null ? "" : Math.round(p.value * 100) + "%";
    box.querySelector(".pg-track").classList.toggle("indeterminate", p.value == null);
    box.querySelector(".pg-fill").style.width = p.value == null ? "" : Math.max(2, p.value * 100) + "%";
  }

  _progressEnd() {
    this._progress = null;
    this._render();
  }

  _progressHtml() {
    const p = this._progress;
    if (!p) return "";
    const det = p.value == null;
    return `
      <div class="progress" role="status" aria-live="polite">
        <div class="pg-head">
          <span class="spinner" aria-hidden="true"></span>
          <span class="pg-label">${esc(p.label)}</span>
          <span class="pg-pct">${det ? "" : Math.round(p.value * 100) + "%"}</span>
        </div>
        <div class="pg-track ${det ? "indeterminate" : ""}"><div class="pg-fill" style="${det ? "" : `width:${Math.max(2, p.value * 100)}%`}"></div></div>
        <div class="pg-detail">${esc(p.detail || "")}</div>
      </div>`;
  }

  /**
   * In-panel dialog (instead of the browser's confirm/prompt).
   * Resolves to true (confirm), the entered string (with input), or null (cancelled).
   */
  _dialog({ title, text = "", html = null, ok, danger = false, input = null, cancel = true, wide = false }) {
    return new Promise((resolve) => {
      const t = this._t.bind(this);
      const el = document.createElement("div");
      el.className = "dlg-backdrop";
      el.innerHTML = `
        <div class="dlg ${wide ? "wide" : ""}" role="dialog" aria-modal="true" aria-labelledby="dlg-title">
          <h2 id="dlg-title">${esc(title)}</h2>
          <div class="dlg-body">${
            html ??
            String(text)
              .split(/\n\s*\n/)
              .map((p) => `<p>${esc(p)}</p>`)
              .join("")
          }</div>
          ${
            input
              ? `<input class="dlg-input" type="text" inputmode="decimal" autocomplete="off"
                   value="${esc(input.value || "")}" placeholder="${esc(input.placeholder || "")}">
                 <div class="dlg-err"></div>`
              : ""
          }
          <div class="dlg-actions">
            ${cancel ? `<button class="dlg-cancel">${esc(t("dlg_cancel"))}</button>` : ""}
            <button class="primary dlg-ok ${danger ? "danger" : ""}">${esc(ok)}</button>
          </div>
        </div>`;
      const field = el.querySelector(".dlg-input");
      const close = (value) => {
        document.removeEventListener("keydown", onKey, true);
        el.remove();
        this._dlg = null;
        resolve(value);
      };
      const submit = () => {
        if (!field) return close(true);
        const v = field.value.trim();
        const err = input.validate ? input.validate(v) : null;
        if (err) {
          el.querySelector(".dlg-err").textContent = err;
          field.focus();
          return;
        }
        close(v);
      };
      const onKey = (e) => {
        if (e.key === "Escape") {
          e.stopPropagation();
          close(null);
        } else if (e.key === "Enter" && field && e.composedPath().includes(field)) {
          e.preventDefault();
          submit();
        }
      };
      el.addEventListener("click", (e) => {
        if (e.target === el) close(null);
      });
      el.querySelector(".dlg-cancel")?.addEventListener("click", () => close(null));
      el.querySelector(".dlg-ok").addEventListener("click", submit);
      document.addEventListener("keydown", onKey, true);
      this._dlg = el;
      this.shadowRoot.appendChild(el);
      (field || el.querySelector(".dlg-ok")).focus();
      if (field) field.select();
    });
  }

  set hass(hass) {
    this._hass = hass;
    const lang = this._pickLang(hass);
    const langChanged = lang !== this._lang;
    this._lang = lang;
    if (!this._loaded) {
      this._loaded = true;
      this._load(false);
    } else if (langChanged) {
      this._render();
    }
  }

  set narrow(v) {
    this._narrow = v;
    this._render();
  }

  _pickLang(hass) {
    const full = (hass?.locale?.language || hass?.language || "en").toLowerCase();
    if (I18N[full]) return full;
    const base = full.split("-")[0];
    return I18N[base] ? base : "en";
  }

  _t(key, vars = {}) {
    const str = I18N[this._lang]?.[key] ?? I18N.en[key] ?? key;
    return str.replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? `{${k}}`));
  }

  async _ws(type, extra = {}) {
    return this._hass.callWS({ type: `${DOMAIN}/${type}`, ...extra });
  }

  _err(e) {
    return e?.message || e?.code || String(e);
  }

  async _load(refresh) {
    const own = !this._progress;
    if (own) this._progressStart(this._t(refresh ? "pg_refresh" : "pg_load"), "", null);
    if (refresh) this._busy.add("refresh");
    let err = null;
    try {
      const res = await this._ws("devices", { refresh });
      this._devices = res.devices;
      this._status = res.status;
    } catch (e) {
      err = e;
    }
    this._busy.delete("refresh");
    if (own) this._progressEnd();
    if (err) this._setMsg(this._t("msg_error", { e: this._err(err) }), true);
    else this._render();
  }

  async _scan() {
    const SECONDS = 12;
    this._busy.add("scan");
    this._setMsg("");
    const t0 = Date.now();
    const tick = () => {
      const el = (Date.now() - t0) / 1000;
      this._progressUpdate({
        value: Math.min(el / SECONDS, 0.99),
        detail: this._t("pg_scan_detail", { s: Math.max(0, Math.ceil(SECONDS - el)) }),
      });
    };
    this._progressStart(this._t("pg_scan"), this._t("pg_scan_detail", { s: SECONDS }), 0);
    const timer = setInterval(tick, 200);
    let err = null;
    try {
      await this._ws("scan", { seconds: SECONDS });
    } catch (e) {
      err = e;
    }
    clearInterval(timer);
    this._busy.delete("scan");
    this._progressEnd();
    await this._load(false);
    if (err) this._setMsg(this._t("msg_scan_error", { e: this._err(err) }), true);
  }

  async _deepScan() {
    this._busy.add("deep");
    this._setMsg("");
    this._progressStart(this._t("pg_deep"), this._t("pg_deep_start"), null);
    const poll = setInterval(async () => {
      try {
        const p = await this._ws("deep_scan_progress");
        if (p.phase === "sweep" && p.total)
          this._progressUpdate({ value: 0.6 * (p.done / p.total), detail: this._t("pg_deep_sweep", p) });
        else if (p.phase === "match")
          this._progressUpdate({
            value: 0.6 + 0.4 * (p.total ? p.done / p.total : 1),
            detail: this._t("pg_deep_match", p),
          });
      } catch (e) {
        /* ignore: next poll */
      }
    }, 700);
    let msg;
    let isErr = false;
    try {
      const r = await this._ws("deep_scan");
      const names = r.matches.length ? ": " + r.matches.map((m) => `${m.name} (${m.ip}, v${m.version})`).join(", ") : "";
      msg = this._t("msg_deep_done", {
        s: r.seconds,
        open: r.open,
        unclaimed: r.unclaimed,
        found: r.matches.length,
        names,
      });
      if (r.unmatched_ips.length) msg += this._t("msg_deep_unmatched", { ips: r.unmatched_ips.join(", ") });
    } catch (e) {
      msg = this._t("msg_scan_error", { e: this._err(e) });
      isErr = true;
    }
    clearInterval(poll);
    this._busy.delete("deep");
    this._progressEnd();
    await this._load(false);
    this._setMsg(msg, isErr ? "error" : "success");
  }

  async _localControl(id) {
    const d = this._devices.find((x) => x.id === id);
    const enable = !d.local.local_control;
    const q = enable
      ? this._t("lc_confirm_on", { name: d.name, n: d.local.supported.length + 1 })
      : this._t("lc_confirm_off", { name: d.name });
    const ok = await this._dialog({
      title: this._t(enable ? "lc_off" : "lc_stop") + " – " + d.name,
      text: q,
      ok: this._t(enable ? "lc_off" : "lc_stop"),
    });
    if (!ok) return;
    this._busy.add(id);
    this._render();
    try {
      await this._ws("local_control", { device_id: id, enabled: enable });
      // the integration reloads; give it a moment before refreshing
      await new Promise((r) => setTimeout(r, 4000));
    } catch (e) {
      this._setMsg(this._t("msg_error", { e: this._err(e) }), true);
    }
    this._busy.delete(id);
    await this._load(false);
    const nd = this._devices.find((x) => x.id === id);
    if (enable) this._setMsg(this._t("lc_done_on", { name: d.name, ids: (nd?.local.entities || []).filter(Boolean).join(", ") }), "success");
    else this._setMsg(this._t("lc_done_off", { name: d.name }), "success");
  }

  async _switchTest(id) {
    const d = this._devices.find((x) => x.id === id);
    const on = d.local.switch_on;
    const first = this._t(on === false ? "st_on" : "st_off");
    const second = this._t(on === false ? "st_off" : "st_on");
    const ok = await this._dialog({
      title: this._t("btn_swtest") + " – " + d.name,
      text: this._t("swtest_confirm", { name: d.name, first, second }),
      ok: this._t("btn_swtest"),
      danger: true,
    });
    if (!ok) return;
    this._busy.add(id);
    this._busy.add("sw:" + id);
    this._render();
    try {
      const r = await this._ws("switch_test", { device_id: id });
      if (r.ok) {
        const f = this._t(r.steps[0].value ? "st_on" : "st_off");
        const s = this._t(r.steps[1].value ? "st_on" : "st_off");
        this._setMsg(this._t("swtest_ok", { name: d.name, first: f, second: s, ms1: r.steps[0].ms, ms2: r.steps[1].ms }), "success");
      } else {
        const e = this._t("swtest_e_" + r.error) + (r.detail ? ` (${r.detail})` : "");
        this._setMsg(this._t("swtest_fail", { name: d.name, e }), true);
      }
    } catch (e) {
      this._setMsg(this._t("msg_error", { e: this._err(e) }), true);
    }
    this._busy.delete(id);
    this._busy.delete("sw:" + id);
    this._render();
  }

  _controlCell(d) {
    const t = this._t.bind(this);
    const busy = this._busy.has(d.id);
    if (d.local.local_control) {
      const st =
        d.local.connected === true
          ? `<span class="state ok">● ${esc(t("lc_connected"))}</span>`
          : d.local.connected === false
          ? `<span class="state warn" title="${esc(d.local.connection_error || "")}">☁ ${esc(t("lc_fallback"))}</span>`
          : `<span class="muted">${esc(t("lc_pending"))}</span>`;
      return `<div><b class="state ok">✔ ${esc(t("lc_on"))}</b></div><div class="sub">${st}</div>
        <div class="lcbtns">
          <button data-act="swtest" data-id="${d.id}" title="${esc(t("swtest_tip"))}" ${busy || d.local.connected !== true ? "disabled" : ""}>${this._busy.has("sw:" + d.id) ? "…" : esc(t("btn_swtest"))}</button>
          <button data-act="lc" data-id="${d.id}" ${busy ? "disabled" : ""}>${busy ? "…" : esc(t("lc_stop"))}</button>
        </div>`;
    }
    if (!d.local.supported.length) return `<span class="muted sub">${esc(t("lc_unsupported"))}</span>`;
    const ready = d.local.state === "ok" || d.local.cloud_push;
    const hint = d.local.state === "ok" ? "" : d.local.cloud_push ? t("lc_cloud_push") : t("lc_no_ip");
    return `<button class="primary" data-act="lc" data-id="${d.id}" ${busy || !ready ? "disabled" : ""}
      title="${esc(hint)}">${busy ? "…" : esc(t("lc_off"))}</button>`;
  }

  async _probe(id) {
    this._busy.add(id);
    this._render();
    let msg = "";
    let isErr = false;
    try {
      const r = await this._ws("probe", { device_id: id });
      this._expanded.add(id);
      if (r.ok) msg = this._t("msg_probe_ok", { name: this._name(id), version: r.version, ms: r.ms });
      else {
        msg = this._t("msg_probe_fail", { name: this._name(id), error: r.error });
        isErr = true;
      }
    } catch (e) {
      msg = this._t("msg_probe_error", { e: this._err(e) });
      isErr = true;
    }
    this._busy.delete(id);
    await this._load(false);
    this._setMsg(msg, isErr);
  }

  async _probeAll() {
    const targets = this._devices.filter((d) => d.local.ip && d.local_key);
    this._busy.add("probe-all");
    this._setMsg("");
    this._progressStart(this._t("pg_test"), "", 0);
    for (const [i, d] of targets.entries()) {
      this._progressUpdate({
        value: i / targets.length,
        detail: this._t("pg_test_detail", { name: d.name, i: i + 1, n: targets.length }),
      });
      this._busy.add(d.id);
      try {
        await this._ws("probe", { device_id: d.id });
      } catch (e) {
        /* shown per row after reload */
      }
      this._busy.delete(d.id);
    }
    this._progressUpdate({ value: 1 });
    this._busy.delete("probe-all");
    this._progressEnd();
    await this._load(false);
    const ok = this._devices.filter((d) => d.local.state === "ok").length;
    this._setMsg(this._t("msg_done", { ok, n: targets.length }), "success");
  }

  async _setIp(id) {
    const d = this._devices.find((x) => x.id === id);
    const ipv4 = /^(25[0-5]|2[0-4]\d|1?\d?\d)(\.(25[0-5]|2[0-4]\d|1?\d?\d)){3}$/;
    const ip = await this._dialog({
      title: this._t("dlg_ip_title") + " – " + d.name,
      text: this._t("prompt_ip", { name: d.name }),
      ok: this._t("dlg_save"),
      input: {
        value: d.local.manual_ip || d.local.ip || "",
        placeholder: this._t("dlg_ip_ph"),
        validate: (v) => (v === "" || ipv4.test(v) ? null : this._t("dlg_ip_bad")),
      },
    });
    if (ip === null) return;
    await this._ws("set_ip", { device_id: id, ip });
    await this._load(false);
  }

  async _export() {
    try {
      const data = await this._ws("export");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "tuya-devices.json";
      a.click();
      URL.revokeObjectURL(a.href);
      this._setMsg(this._t("msg_export"));
    } catch (e) {
      this._setMsg(this._t("msg_export_error", { e: this._err(e) }), true);
    }
  }

  _copy(text, whatKey) {
    const what = this._t(whatKey);
    navigator.clipboard?.writeText(text).then(
      () => this._setMsg(this._t("msg_copied", { what })),
      () => this._setMsg(this._t("msg_copy_denied"), true)
    );
  }

  _name(id) {
    return this._devices.find((d) => d.id === id)?.name || id;
  }

  _setMsg(text, error = false) {
    this._message = text;
    this._messageKind = error === true ? "error" : error || "info";
    this._render();
  }

  _visible() {
    const q = this._search.toLowerCase();
    return this._devices.filter((d) => {
      if (q && !`${d.name} ${d.id} ${d.product_name} ${d.local.ip || ""}`.toLowerCase().includes(q)) return false;
      const s = d.local.state;
      if (this._filter === "ok") return s === "ok";
      if (this._filter === "problems") return s !== "ok" && s !== "sleepy" && s !== "sub";
      return true;
    });
  }

  _row(d) {
    const t = this._t.bind(this);
    const state = STATE_ICON[d.local.state] ? d.local.state : "unknown";
    const [icon, cls] = STATE_ICON[state];
    const label = t(`st_${state}`);
    const key = d.local_key
      ? this._revealed.has(d.id)
        ? `<code>${esc(d.local_key)}</code>`
        : `<code>••••••••••</code>`
      : `<span class="muted">—</span>`;
    const busy = this._busy.has(d.id);
    const seen =
      d.local.last_seen_ago != null
        ? `<div class="sub">${esc(t("seen", { ago: this._ago(d.local.last_seen_ago) }))}</div>`
        : "";
    const manual = d.local.manual_ip ? ` <span class="tag">${esc(t("manual"))}</span>` : "";
    const exp = this._expanded.has(d.id);
    return `
      <tr class="dev ${exp ? "open" : ""}">
        <td class="c-dev">
          <button class="link" data-act="expand" data-id="${d.id}">${exp ? "▾" : "▸"}</button>
          <b>${esc(d.name)}</b>
          <div class="sub">${esc(d.product_name || "")} · ${esc(d.category)}</div>
        </td>
        <td class="c-cloud" data-label="${esc(t("col_cloud"))}"><span class="dot ${d.online ? "on" : "off"}"></span>${esc(t(d.online ? "online" : "offline"))}</td>
        <td class="c-id" data-label="${esc(t("col_id"))}"><code class="id" title="${esc(t("tip_copy"))}" data-act="copy-id" data-id="${d.id}">${esc(d.id)}</code></td>
        <td class="nowrap c-key" data-label="${esc(t("col_key"))}">${key}
          ${
            d.local_key
              ? `<button class="icon" title="${esc(t("tip_reveal"))}" data-act="reveal" data-id="${d.id}">👁</button>
          <button class="icon" title="${esc(t("tip_copy"))}" data-act="copy-key" data-id="${d.id}">⧉</button>`
              : ""
          }
        </td>
        <td class="nowrap c-ip" data-label="${esc(t("col_ip"))}">${d.local.ip ? `<code>${esc(d.local.ip)}</code>${manual}` : `<span class="muted">—</span>`}
          <button class="icon" title="${esc(t("tip_ip"))}" data-act="ip" data-id="${d.id}">✎</button>${seen}</td>
        <td class="c-ver" data-label="${esc(t("col_version"))}">${d.local.version ? esc(d.local.version) : `<span class="muted">?</span>`}</td>
        <td class="c-state" data-label="${esc(t("col_local"))}"><span class="state ${cls}" title="${esc(label)}">${icon} ${esc(label)}</span></td>
        <td class="nowrap c-act">
          <button data-act="probe" data-id="${d.id}" ${busy || !d.local.ip ? "disabled" : ""}>${busy ? "…" : esc(t("btn_probe"))}</button>
        </td>
        <td class="c-ctl" data-label="${esc(t("col_control"))}">${this._controlCell(d)}</td>
      </tr>
      ${exp ? `<tr class="detail"><td colspan="9">${this._detail(d)}</td></tr>` : ""}`;
  }

  _detail(d) {
    const t = this._t.bind(this);
    const p = d.local.probe || {};
    const dpRows = Object.entries(d.dps)
      .map(
        ([id, v]) =>
          `<tr><td>${esc(id)}</td><td><code>${esc(v.code)}</code></td><td>${esc(v.type)}</td>
           <td>${esc(JSON.stringify(d.status[v.code] ?? ""))}</td>
           <td>${p.dps ? esc(JSON.stringify(p.dps[id] ?? "")) : ""}</td></tr>`
      )
      .join("");
    const probeTxt = p.at
      ? p.ok
        ? `<span class="state ok">✔ OK</span> ${esc(t("d_version", { v: p.version, ms: p.ms }))}`
        : `<span class="state err">✖ ${esc(p.error)}</span>`
      : esc(t("d_not_tested"));
    return `
      <div class="grid">
        <div><b>${esc(t("d_last_test"))}</b> ${probeTxt}</div>
        <div><b>${esc(t("d_cloud_ip"))}</b> <span class="cloud-ip">${esc(d.cloud_ip || "—")}</span></div>
        <div><b>${esc(t("d_product"))}</b> <code>${esc(d.product_id)}</code></div>
        <div><b>${esc(t("d_support_local"))}</b> ${esc(t(d.support_local ? "yes" : "no_unknown"))}</div>
        ${d.sub ? `<div><b>${esc(t("d_node"))}</b> <code>${esc(d.node_id || "")}</code> ${esc(t("d_via_gw"))}</div>` : ""}
      </div>
      ${
        dpRows
          ? `<div class="dpswrap"><table class="dps"><thead><tr><th>${esc(t("d_dp"))}</th><th>${esc(t("d_code"))}</th><th>${esc(t("d_type"))}</th><th>${esc(t("d_cloud_val"))}</th><th>${esc(t("d_local_val"))}</th></tr></thead><tbody>${dpRows}</tbody></table></div>`
          : `<p class="muted">${esc(t("d_no_mapping", { dps: JSON.stringify(p.dps || {}) }))}</p>`
      }`;
  }

  _ago(s) {
    if (s < 90) return this._t("ago_s", { n: s });
    if (s < 5400) return this._t("ago_m", { n: Math.round(s / 60) });
    if (s < 172800) return this._t("ago_h", { n: Math.round(s / 3600) });
    return this._t("ago_d", { n: Math.round(s / 86400) });
  }

  _render() {
    if (!this.shadowRoot) return;
    const t = this._t.bind(this);
    const vis = this._visible();
    const count = (s) => this._devices.filter((d) => d.local.state === s).length;
    const st = this._status;
    const portWarn =
      st && Object.keys(st.port_errors || {}).length
        ? `<div class="msg warn"><span class="msg-ic" aria-hidden="true">!</span><span class="msg-text">${esc(
            t("port_warn", {
              ports: Object.entries(st.port_errors)
                .map(([p, e]) => `${p} (${e})`)
                .join(", "),
            })
          )}</span></div>`
        : "";
    const searchFocused = this.shadowRoot.activeElement?.id === "search";
    const filters = [
      ["all", "f_all"],
      ["ok", "f_ok"],
      ["problems", "f_problems"],
    ];
    this.shadowRoot.innerHTML = `
      <style>${STYLE}</style>
      <div class="toolbar">
        ${this._narrow ? `<ha-menu-button></ha-menu-button>` : ""}
        <h1>${LOGO_SVG}<span>${esc(t("title"))}</span></h1>
        <span class="grow"></span>
        <button data-act="refresh" ${this._progress ? "disabled" : ""}>${esc(t("btn_refresh"))}</button>
        <button data-act="scan" ${this._progress ? "disabled" : ""}>${esc(t("btn_scan"))}</button>
        <button data-act="deep" title="${esc(t("deep_tip"))}" ${this._progress ? "disabled" : ""}>${esc(t("btn_deep"))}</button>
        <button data-act="probe-all" ${this._progress ? "disabled" : ""}>${esc(t("btn_probe_all"))}</button>
        <button data-act="export">${esc(t("btn_export"))}</button>
        <button class="help-btn" data-act="help" title="${esc(t("help"))}" aria-label="${esc(t("help"))}">?</button>
      </div>
      <div class="content">
        ${this._gsHtml()}
        <div class="summary">
          <span><b>${this._devices.length}</b> ${esc(t("sum_devices"))}</span>
          <span class="state ok">✔ ${count("ok")} ${esc(t("sum_ok"))}</span>
          <span class="state found">● ${count("found")} ${esc(t("sum_found"))}</span>
          <span class="state err">✖ ${count("error")} ${esc(t("sum_error"))}</span>
          <span class="state warn">? ${count("unknown")} ${esc(t("sum_unknown"))}</span>
          <span class="state muted">🔋 ${count("sleepy")} ${esc(t("sum_sleepy"))}</span>
          ${
            st
              ? `<span class="muted">${esc(t("sum_source"))}: ${esc(t(st.source === "qr" ? "src_qr" : "src_tuya"))} · ${st.discovered} ${esc(t("sum_broadcasts"))}</span>`
              : ""
          }
        </div>
        ${portWarn}
        ${this._progressHtml()}
        ${
          this._message
            ? `<div class="msg ${this._messageKind}" role="${this._messageKind === "error" ? "alert" : "status"}">
                 <span class="msg-ic" aria-hidden="true">${{ error: "!", success: "✓", info: "i" }[this._messageKind] || "i"}</span>
                 <span class="msg-text">${esc(this._message)}</span>
                 <button class="icon msg-x" data-act="dismiss" title="${esc(t("dismiss"))}" aria-label="${esc(t("dismiss"))}">✕</button>
               </div>`
            : ""
        }
        <div class="filters">
          <input id="search" placeholder="${esc(t("search"))}" value="${esc(this._search)}">
          ${filters
            .map(
              ([k, l]) =>
                `<button class="chip ${this._filter === k ? "sel" : ""}" data-act="filter" data-id="${k}">${esc(t(l))}</button>`
            )
            .join("")}
        </div>
        <div class="tablewrap">
          <table class="main">
            <thead><tr><th>${esc(t("col_device"))}</th><th>${esc(t("col_cloud"))}</th><th>${esc(t("col_id"))}</th><th>${esc(t("col_key"))}</th><th>${esc(t("col_ip"))}</th><th>${esc(t("col_version"))}</th><th>${esc(t("col_local"))}</th><th></th><th>${esc(t("col_control"))}</th></tr></thead>
            <tbody>${vis.map((d) => this._row(d)).join("") || `<tr><td colspan="9" class="muted">${esc(t("no_devices"))}</td></tr>`}</tbody>
          </table>
        </div>
        <p class="muted foot">${esc(t("foot"))}</p>
      </div>`;
    if (this._dlg) this.shadowRoot.appendChild(this._dlg);
    const search = this.shadowRoot.getElementById("search");
    search.addEventListener("input", (e) => {
      this._search = e.target.value;
      const pos = e.target.selectionStart;
      this._render();
      const s = this.shadowRoot.getElementById("search");
      s.focus();
      s.setSelectionRange(pos, pos);
    });
    if (searchFocused) search.focus();
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    this.shadowRoot.querySelectorAll("[data-act]").forEach((el) =>
      el.addEventListener("click", () => this._action(el.dataset.act, el.dataset.id))
    );
  }

  _action(act, id) {
    const d = this._devices.find((x) => x.id === id);
    switch (act) {
      case "refresh":
        return this._load(true);
      case "scan":
        return this._scan();
      case "deep":
        return this._deepScan();
      case "lc":
        return this._localControl(id);
      case "swtest":
        return this._switchTest(id);
      case "probe-all":
        return this._probeAll();
      case "export":
        return this._export();
      case "help":
        return this._help();
      case "gs-hide":
        return this._gsHide();
      case "all-local":
        return this._allLocal();
      case "dismiss":
        return this._setMsg("");
      case "filter":
        this._filter = id;
        return this._render();
      case "expand":
        this._expanded.has(id) ? this._expanded.delete(id) : this._expanded.add(id);
        return this._render();
      case "reveal":
        this._revealed.has(id) ? this._revealed.delete(id) : this._revealed.add(id);
        return this._render();
      case "copy-key":
        return this._copy(d.local_key, "what_key");
      case "copy-id":
        return this._copy(d.id, "what_id");
      case "ip":
        return this._setIp(id);
      case "probe":
        return this._probe(id);
    }
  }
}

const LOGO_SVG = `<svg class="logo" viewBox="0 0 256 256" aria-hidden="true">
  <rect x="8" y="8" width="240" height="240" rx="52" fill="#16a085"/>
  <g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">
    <polyline points="58,146 128,88 198,146" stroke-width="16"/>
    <rect x="85" y="143" width="86" height="64" rx="6" stroke-width="14"/>
  </g>
  <rect x="114" y="168" width="28" height="46" rx="4" fill="#fff"/>
  <g fill="#fff"><circle cx="172" cy="64" r="16"/><circle cx="190" cy="54" r="22"/><circle cx="210" cy="64" r="15"/>
    <rect x="156" y="62" width="69" height="18" rx="9"/></g>
  <line x1="160" y1="84" x2="222" y2="30" stroke="#16a085" stroke-width="15" stroke-linecap="round"/>
  <line x1="160" y1="84" x2="222" y2="30" stroke="#fff" stroke-width="7" stroke-linecap="round"/>
</svg>`;

const STYLE = `
  :host { display:block; background:var(--primary-background-color); color:var(--primary-text-color);
    font-family:var(--paper-font-body1_-_font-family, Roboto, sans-serif); min-height:100vh; }
  .toolbar { display:flex; align-items:center; gap:8px; flex-wrap:wrap; padding:8px 16px; min-height:56px; box-sizing:border-box;
    background:var(--app-header-background-color, var(--primary-color)); color:var(--app-header-text-color, #fff); }
  .toolbar h1 { font-size:20px; font-weight:400; margin:0; display:flex; align-items:center; gap:10px; }
  .toolbar h1 .logo { width:30px; height:30px; flex:none; }
  .toolbar button { background:rgba(255,255,255,.15); color:inherit; border:1px solid rgba(255,255,255,.35); }
  .grow { flex:1; }
  .content { padding:16px; }
  button { font:inherit; font-size:13px; padding:6px 10px; border-radius:6px; cursor:pointer;
    border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); }
  button:disabled { opacity:.45; cursor:default; }
  button.primary { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:var(--primary-color); }
  button.icon { padding:2px 5px; border:none; background:none; font-size:14px; }
  button.link { border:none; background:none; padding:0 4px 0 0; color:var(--primary-color); }
  .summary { display:flex; flex-wrap:wrap; gap:14px; align-items:center; margin-bottom:12px; font-size:14px; }
  /* Messages: tinted box with a round icon, in the spirit of HA's ha-alert */
  .msg { --c: var(--info-color, #039be5); display:flex; align-items:flex-start; gap:12px; padding:10px 8px 10px 12px;
    margin-bottom:12px; border-radius:8px; font-size:14px; line-height:1.4;
    background:color-mix(in srgb, var(--c) 12%, var(--card-background-color, #fff)); }
  .msg.success { --c: var(--success-color, #43a047); }
  .msg.error { --c: var(--error-color, #db4437); }
  .msg.warn { --c: var(--warning-color, #ffa600); }
  .msg-ic { flex:none; width:20px; height:20px; border-radius:50%; background:var(--c); color:#fff;
    display:inline-flex; align-items:center; justify-content:center; font-size:12px; font-weight:700; margin-top:1px; }
  .msg-text { flex:1; min-width:0; overflow-wrap:anywhere; }
  .msg-x { flex:none; color:var(--secondary-text-color); font-size:12px; padding:2px 6px; }

  /* Progress card */
  .progress { background:var(--card-background-color); border-radius:var(--ha-card-border-radius, 12px);
    box-shadow:var(--ha-card-box-shadow, 0 1px 2px rgba(0,0,0,.15)); padding:14px 16px; margin-bottom:12px; }
  .pg-head { display:flex; align-items:center; gap:10px; font-size:15px; font-weight:500; }
  .pg-label { flex:1; }
  .pg-pct { font-variant-numeric:tabular-nums; color:var(--secondary-text-color); font-weight:400; font-size:13px; }
  .pg-track { position:relative; height:6px; border-radius:3px; overflow:hidden; margin:10px 0 8px;
    background:color-mix(in srgb, var(--primary-color) 18%, transparent); }
  .pg-fill { position:absolute; left:0; top:0; bottom:0; width:0; border-radius:3px; background:var(--primary-color);
    transition:width .3s ease; }
  .pg-track.indeterminate .pg-fill { width:35%; animation:pg-slide 1.3s ease-in-out infinite; transition:none; }
  @keyframes pg-slide { from { left:-35%; } to { left:100%; } }
  .pg-detail { font-size:12px; color:var(--secondary-text-color); min-height:16px; font-variant-numeric:tabular-nums; }
  .spinner { width:16px; height:16px; border-radius:50%; flex:none;
    border:2px solid color-mix(in srgb, var(--primary-color) 25%, transparent); border-top-color:var(--primary-color);
    animation:spin .8s linear infinite; }
  @keyframes spin { to { transform:rotate(360deg); } }
  @media (prefers-reduced-motion: reduce) {
    .spinner, .pg-track.indeterminate .pg-fill { animation-duration:3s; }
  }
  .filters { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px; }
  #search { flex:1; min-width:180px; padding:7px 10px; border-radius:6px; border:1px solid var(--divider-color);
    background:var(--card-background-color); color:var(--primary-text-color); font:inherit; }
  .chip.sel { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:var(--primary-color); }
  .tablewrap { overflow-x:auto; background:var(--card-background-color); border-radius:var(--ha-card-border-radius, 12px);
    box-shadow:var(--ha-card-box-shadow, 0 1px 2px rgba(0,0,0,.15)); }
  table.main { width:100%; border-collapse:collapse; font-size:13px; }
  table.main th { text-align:left; padding:10px 8px; border-bottom:1px solid var(--divider-color); font-weight:500;
    color:var(--secondary-text-color); white-space:nowrap; }
  table.main td { padding:8px; border-bottom:1px solid var(--divider-color); vertical-align:top; }
  tr.open td { border-bottom:none; }
  tr.detail td { background:var(--secondary-background-color); }
  .sub { font-size:11px; color:var(--secondary-text-color); margin-top:2px; }
  .nowrap { white-space:nowrap; }
  code { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:12px; }
  code.id { cursor:copy; }
  .muted { color:var(--secondary-text-color); }
  .tag { font-size:10px; padding:1px 5px; border-radius:4px; background:var(--secondary-background-color); }
  .dot { display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px; }
  .dot.on { background:var(--success-color, #43a047); } .dot.off { background:var(--disabled-text-color, #999); }
  .state { white-space:nowrap; }
  .state.ok { color:var(--success-color, #2e7d32); } .state.err { color:var(--error-color, #c62828); }
  .state.found { color:var(--info-color, #1e88e5); } .state.warn { color:var(--warning-color, #ef6c00); }
  .state.muted { color:var(--secondary-text-color); }
  .grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:6px 16px; margin-bottom:10px; }
  table.dps { border-collapse:collapse; font-size:12px; }
  table.dps th, table.dps td { padding:3px 10px 3px 0; text-align:left; border:none; }
  .foot { font-size:12px; margin-top:12px; }
  .dpswrap { overflow-x:auto; }
  .dlg-backdrop { position:fixed; inset:0; z-index:10; display:flex; align-items:center; justify-content:center;
    background:rgba(0,0,0,.45); padding:16px; box-sizing:border-box; }
  .dlg { background:var(--card-background-color, #fff); color:var(--primary-text-color);
    border-radius:var(--ha-dialog-border-radius, 24px); padding:24px; width:100%; max-width:460px;
    box-shadow:0 8px 32px rgba(0,0,0,.35); box-sizing:border-box; max-height:90vh; overflow:auto; }
  .dlg h2 { margin:0 0 12px; font-size:20px; font-weight:400; overflow-wrap:anywhere; }
  .dlg-body p { margin:0 0 10px; font-size:14px; line-height:1.45; color:var(--secondary-text-color); }
  .dlg-input { width:100%; box-sizing:border-box; padding:10px 12px; margin-top:4px; border-radius:6px; font:inherit;
    border:1px solid var(--divider-color); background:var(--secondary-background-color); color:var(--primary-text-color); }
  .dlg-input:focus { outline:2px solid var(--primary-color); outline-offset:-1px; }
  .dlg-err { color:var(--error-color, #db4437); font-size:12px; min-height:16px; margin-top:4px; }
  .dlg-actions { display:flex; justify-content:flex-end; gap:8px; margin-top:16px; flex-wrap:wrap; }
  .dlg-actions button { padding:8px 16px; }
  button.primary.danger { background:var(--warning-color, #ef6c00); border-color:var(--warning-color, #ef6c00); }
  /* Getting started card */
  .gs { background:var(--card-background-color); border-radius:var(--ha-card-border-radius, 12px);
    box-shadow:var(--ha-card-box-shadow, 0 1px 2px rgba(0,0,0,.15)); padding:16px; margin-bottom:12px; }
  .gs-head { display:flex; align-items:flex-start; gap:8px; margin-bottom:12px; }
  .gs-head > div { flex:1; min-width:0; }
  .gs h2 { margin:0 0 2px; font-size:18px; font-weight:400; }
  .gs-help { font-size:13px; padding:4px 6px; }
  .gs-steps { list-style:none; margin:0; padding:0; display:grid; gap:2px; }
  .gs-steps li { display:flex; align-items:center; gap:12px; padding:8px; border-radius:8px; }
  .gs-steps li.current { background:color-mix(in srgb, var(--primary-color) 9%, transparent); }
  .gs-num { flex:none; width:26px; height:26px; border-radius:50%; display:inline-flex; align-items:center;
    justify-content:center; font-size:13px; font-weight:500; color:var(--secondary-text-color);
    border:1.5px solid var(--divider-color); box-sizing:border-box; }
  .gs-steps li.current .gs-num { border-color:var(--primary-color); color:var(--primary-color); }
  .gs-steps li.done .gs-num { background:var(--success-color, #43a047); border-color:var(--success-color, #43a047); color:#fff; }
  .gs-steps li.done .gs-t { color:var(--secondary-text-color); }
  .gs-txt { flex:1; min-width:0; }
  .gs-t { font-size:14px; font-weight:500; }
  .gs-steps button { flex:none; }
  @container (max-width: 520px) {
    .gs-steps li { flex-wrap:wrap; }
    .gs-steps li button { margin-left:38px; }
  }

  /* Help button + help dialog */
  .toolbar button.help-btn { width:32px; height:32px; padding:0; border-radius:50%; font-weight:700; font-size:15px; flex:none; }
  .dlg.wide { max-width:640px; }
  .help h3 { font-size:15px; font-weight:500; margin:18px 0 6px; color:var(--primary-text-color); }
  .help h3:first-child { margin-top:0; }
  .help dl { margin:0 0 4px; display:grid; grid-template-columns:minmax(120px, 34%) 1fr; gap:6px 14px; font-size:14px; }
  .help dt { font-weight:500; color:var(--primary-text-color); }
  .help dd { margin:0; color:var(--secondary-text-color); line-height:1.4; }
  @media (max-width: 520px) {
    .help dl { grid-template-columns:1fr; gap:0; }
    .help dd { margin-bottom:8px; }
  }
  .dlg-body ul.names { margin:0 0 10px; padding-left:20px; font-size:14px; max-height:30vh; overflow:auto; }
  .lcbtns { display:flex; gap:6px; flex-wrap:wrap; margin-top:4px; }
  code.id, .c-key code { word-break:break-all; }

  /* Narrow panel (phone, or tablet with the sidebar open): every device becomes a card. */
  .content { container-type:inline-size; }
  @container (max-width: 860px) {
    .tablewrap { background:none; box-shadow:none; overflow:visible; }
    table.main, table.main tbody { display:block; }
    table.main thead { display:none; }
    table.main tr.dev { display:grid; grid-template-columns:1fr 1fr; gap:8px 12px; padding:12px;
      margin-bottom:10px; background:var(--card-background-color); border-radius:var(--ha-card-border-radius, 12px);
      box-shadow:var(--ha-card-box-shadow, 0 1px 2px rgba(0,0,0,.15)); }
    table.main tr.dev.open { border-radius:var(--ha-card-border-radius, 12px) var(--ha-card-border-radius, 12px) 0 0; margin-bottom:0; }
    table.main tr.dev td { display:block; padding:0; border:none; min-width:0; }
    table.main td[data-label]::before { content:attr(data-label); display:block; font-size:11px;
      color:var(--secondary-text-color); margin-bottom:2px; }
    table.main td.c-dev { grid-column:1 / -1; font-size:15px; }
    table.main td.c-cloud { order:1; } table.main td.c-ver { order:2; }
    table.main td.c-ip { order:3; } table.main td.c-state { order:4; }
    table.main td.c-id { order:5; } table.main td.c-key { order:6; }
    table.main td.c-act { order:7; } table.main td.c-ctl { order:8; }
    table.main td.c-state .state { white-space:normal; }
    table.main td.c-id, table.main td.c-key, table.main td.c-ctl { grid-column:1 / -1; }
    table.main td.nowrap { white-space:normal; }
    table.main td.c-act { grid-column:1 / -1; display:flex; gap:8px; flex-wrap:wrap; }
    table.main td.c-act button { flex:1; }
    table.main td.c-ctl { border-top:1px solid var(--divider-color); padding-top:8px; }
    table.main tr.detail { display:block; margin-bottom:10px; }
    table.main tr.detail td { display:block; padding:12px; border:none;
      border-radius:0 0 var(--ha-card-border-radius, 12px) var(--ha-card-border-radius, 12px); }
    table.main tbody > tr:not(.dev):not(.detail) td { display:block; padding:12px; border:none; }
  }
  @container (max-width: 420px) {
    .summary { gap:8px 12px; font-size:13px; }
  }
  @media (max-width: 600px) {
    .toolbar { padding:8px 10px; }
    .toolbar h1 { font-size:18px; }
    .toolbar .grow { flex-basis:100%; height:0; }
    .toolbar button { flex:1 1 auto; padding:6px 8px; font-size:12px; }
    .content { padding:10px; }
  }
`;

if (!customElements.get("tuya-lan-manager-panel")) {
  customElements.define("tuya-lan-manager-panel", TuyaLanManagerPanel);
}
