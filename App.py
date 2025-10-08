# schematic_checklist_app.py
"""
Schematic Checklist Generator — Expanded
- Many interfaces with minute-level checklist items + guidance
- Editable checklist, export CSV
- Toggle to show detailed 'how to use' guidance per interface
"""

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Schematic Checklist Generator — Expanded", layout="wide")

# ---------- Expanded Presets with minute-level items ----------
PRESETS = {
    "I2C": [
        "SDA, SCL pins assigned, labelled & direction documented",
        "Pull-up resistor values selected for bus speed (typical 1k–10k)",
        "Pull-up resistor placement (close to master or bus origin)",
        "Verify bus capacitance and select pull-up to meet rise time",
        "Series damping resistors on long lines (10–100Ω) if needed",
        "Level shifter if multiple IO voltages present",
        "ESD diodes near connector or external pins",
        "SCL clock stretching behavior documented and supported",
        "Address map & conflict check for all devices",
        "Testpoints for SDA/SCL and ground for oscilloscope probing",
    ],
    "SPI (single/multi-IO/Quad)": [
        "MOSI, MISO, SCLK, CS nets labelled with direction",
        "Separate CS per slave and pull-ups/pull-downs on CS lines",
        "Series source termination (22–47Ω) near driver for long runs",
        "Series resistors on MISO to protect master if multiple slaves",
        "Clock polarity (CPOL) / phase (CPHA) documented per slave",
        "Level shifting for mixed-voltage devices",
        "Decoupling at each device power pin (0.1µF + 1µF nearby)",
        "ESD protection on external connectors",
        "Consider spread spectrum/clock jitter if clock derived externally",
        "Testpoints on SCLK and MOSI/MISO for logic analyzer",
    ],
    "UART (TTL/RS232/RS485)": [
        "TX/RX pin direction & default state documented",
        "Ground/shield wiring for connectors, common reference",
        "Level translator for RS232/RS485 or transceiver driver",
        "Biasing resistors and termination for RS485 (fail-safe)",
        "Transient/ESD protection on external lines",
        "Check required baud rates and clock tolerances",
        "Connector pinout & shield connection documented",
        "Isolation if long-distance or noisy environment",
        "Loopback/test header provided for quick diagnostics",
    ],
    "Ethernet (RGMII/SPI/SGMII/MII/RMII)": [
        "PHY interface type chosen and pins mapped (RGMII/GMII/etc)",
        "Differential pair impedance and controlled routing rules",
        "TX/RX pair length-matching and skew limits documented",
        "AC coupling caps where required by PHY/SoC (check vendor doc)",
        "Magnetics and RJ45 connector footprint verified",
        "Common-mode choke & EMI components placed near connector",
        "REFCLK and MDIO/MDC management interface and pull-ups",
        "Isolate PHY power domains; note regulator and sequencing",
        "Ethernet LEDs and LED resistor placement",
        "Testpoints for PHY RX/TX and MDIO for debug",
    ],
    "PCIe": [
        "Lane mapping, orientation, and connector pinout validated",
        "Differential pair controlled impedance and spacing",
        "Length matching per-lane within vendor-recommended skew",
        "AC coupling capacitors (if required) placed close to transmitter",
        "REFCLK configuration (common clock / SRIS) documented",
        "Power rails, AUX, and PERST# reset sequencing",
        "Hot-plug and wake signals handled if applicable",
        "Connector keepouts and mechanical clearance checked",
        "JTAG/TEST pins and testpoints for link bring-up",
        "Power/thermal considerations: decoupling and thermal vias",
    ],
    "USB (FS/HS/SS) & USB-C": [
        "D+/D- routed as high-speed differential pair (FS/HS)",
        "Differential impedance ~90Ω (diff); pair length matching",
        "Series resistors (22–27Ω) if recommended by vendor",
        "Vbus power handling: current limit / power switch on schematic",
        "ESD protection and VBUS surge protection",
        "USB-C CC pin pull-up/pull-down resistors per role (Src/Snk)",
        "SuperSpeed pairs: controlled impedance & pair routing rules",
        "Shield connection and ground for connector",
        "Power negotiation and VCONN handling if PD involved",
        "Testpoints for USB lines and VBUS sense",
    ],
    "MIPI CSI / DSI (MIPI interfaces)": [
        "Lane count and data rate selected (x1/x2/x4 lanes)",
        "Differential pair controlled impedance and skew limits",
        "MIPI D-PHY/CLK lanes AC coupling requirements checked",
        "Termination and common-mode choke guidance followed",
        "Clock lane and data lane placement & length matching",
        "Power rail sequencing (camera/serializer/PHY)",
        "Level translators if camera and host use different IO voltages",
        "Connector orientation, pinout and shield wiring",
        "ESD and EMI protection near connector",
        "Provision testpoints and breakout for debug",
    ],
    "MIPI C-PHY / MIPI M-PHY": [
        "Verify PHY type (C-PHY vs D-PHY vs M-PHY) and lane mapping",
        "Follow vendor recommended terminations and AC coupling",
        "Controlled differential/tristate signaling layout rules",
        "Power sequencing per spec and regulator decoupling",
        "Connector pinout and shield connectivity",
        "ESD protection and transient suppression",
        "Test access to lanes for lab instruments or protocol analyzers",
    ],
    "LVDS / RSDS / eDP / HDMI (video) high-speed": [
        "Differential pair controlled impedance and pair spacing",
        "Pair length matching for channels (per panel/vendor guidelines)",
        "AC coupling if recommended by transceiver/panel datasheet",
        "TMDS/EDP lanes routing, spread termination where required",
        "Power sequencing for display panel and logic",
        "Connector pinout, shield, and cable keepout zones",
        "ESD protection on panel connector",
        "DDC/I2C for EDID: pull-ups and shielding",
        "Power rails and backlight/LED drivers documented",
        "Provision testpoints for TMDS/EDP lanes and clocks",
    ],
    "SATA / SAS": [
        "Differential pairs with controlled impedance per SATA spec",
        "Lane routing and connector mapping verified",
        "Power connectors and 3.3/5V handling documented",
        "Hot-plug options and connectors footprint check",
        "ESD and surge protection for external SATA connectors",
        "PHY/reset pin sequencing and device power states",
        "AC coupling caps if required by transceiver",
        "Test access for SATA PHY debugging (oscilloscope/protocol)",
    ],
    "SDIO / SD / eMMC / UFS (storage)": [
        "Signal mapping for CMD, CLK, DAT0..DAT3/4/8 per mode",
        "Level shifting if card/host voltages differ",
        "Pull-ups/pull-downs on CMD/DAT lines per spec",
        "Series resistors on high-speed DAT/CLK lines if required",
        "Decoupling and power sequencing for memory cards",
        "Card detect / write protect pins wiring",
        "ESD protection on external card slot",
        "Routing for HS modes: impedance control and length matching",
        "Testpoints for CMD and DAT lines",
    ],
    "CAN / CAN-FD": [
        "CAN_H/CAN_L differential routing and impedance control",
        "120Ω termination at bus ends and check for single termination",
        "Common-mode chokes where required",
        "Transceiver decoupling and local TVS diodes",
        "Node biasing (fail-safe) resistors documented",
        "Check bitrates supported and transceiver speed grade",
        "ESD/ Surge protection for vehicle networks",
        "Connector pinout and shield connection",
        "Testpoints and isolation provisions for diagnostics",
    ],
    "LIN / FlexRay / Automotive buses": [
        "LIN: pull-up / wake lines and transceiver mapping",
        "LIN: series resistor and transient protection",
        "FlexRay: differential pair routing, termination and timing",
        "Automotive-grade TVS diodes and surge protection",
        "Power domain isolation and reverse-voltage protection",
        "EMC/EMI mitigation: common-mode chokes & filtering",
        "Connector robustness and sealing considerations",
        "Watchdog/reset and sleep/wake control lines",
        "Testpoints for bus logging and diagnostics",
    ],
    "I3C": [
        "I3C SDA/SCL compatibility considerations with I2C",
        "Pull-up/pull-down network and dynamic addressing checks",
        "Hot-join and in-band interrupt (IBI) handling provisions",
        "Level shifting and voltage domain checks",
        "ESD protection and connector wiring",
        "Bus capacitance and timing checks for higher-speed modes",
        "Testpoints for SDA/SCL and SDR/HS modes",
    ],
    "Audio (I2S, PDM, PCM, S/PDIF)": [
        "MCLK, LRCLK, SCLK, SD lines mapped and labelled",
        "Clock domain boundaries, jitter and PLL considerations",
        "Series resistors or source termination on long audio lines",
        "Grounding and star ground for analog/digital separation",
        "Analog input filtering, anti-aliasing for ADC inputs",
        "Decoupling near CODECs and ADC/DAC",
        "ESD on front panel connectors",
        "Provision for headphone detection, mute and HP drivers",
        "Testpoints for clocks and data lines",
    ],
    "JTAG / Boundary Scan / TAP": [
        "TCK, TMS, TDI, TDO, TRST pins labelled & pull-ups/pull-downs",
        "Isolation from other logic and test header footprint",
        "Level shifting for mixed-voltage targets",
        "Testpoint access and TAP chain mapping documented",
        "Short circuit protection and series resistors if needed",
        "Silkscreen labels and mechanical access for probes",
    ],
    "PMIC / Power management": [
        "All regulator outputs and enable pins documented",
        "Decoupling network at each regulator output (0.1uF + bulk)",
        "Power sequencing pins and wake/reset sequencing checked",
        "Thermal and current derating considered",
        "Power good (PG) signal routing and pull-ups/pull-downs",
        "Sense resistors and current limiters placed correctly",
        "Protection: reverse current, hot-swap, input surge",
        "Place VIN filtering (LC/ferrite) for noisy domains",
    ],
    "General digital / GPIO / PWM / ADC / DAC": [
        "Pin direction, default states, and pull-up/pull-downs specified",
        "Voltage domain mapping and level shifter placement",
        "Debounce circuits for mechanical inputs if needed",
        "PWM filtering and output driver sizing",
        "ADC input filtering, source impedance and reference decoupling",
        "Unused pins tied per vendor recommendations",
        "Provision testpoints for measurement of analog/digital signals",
    ],
    # add more as desired...
}

# ---------- Detailed guidance (map interface -> long guidance paragraphs) ----------
GUIDANCE = {
    "I2C": """
Minute guidance — I²C
• Pull-up selection: choose values based on bus capacitance and target speed.
  - For standard/fast-mode (100/400kbps) typical 2.2k–10k; for fast-mode plus (1Mb) use lower values.
• Place pull-ups close to bus origin (master) to get fastest rising edge.
• If multiple voltage domains, choose an appropriate level shifter (FET-based for open-drain).
• Use small series resistors (10–100Ω) for ESD ringing control if lines are long.
• Debug: use logic analyzer on SDA/SCL and check ACK/NACK and clock stretching behavior.
""",
    "SPI (single/multi-IO/Quad)": """
Minute guidance — SPI
• When multiple slaves share MISO, ensure only one drive at a time; add series protection on MISO.
• Series resistors (22–47Ω) near source help with ringing and reflections; avoid too large values for high speeds.
• For quad/dual SPI, carefully map IO mode differences and check software configuration.
• Decoupling: place 0.1µF and 1µF near each device VDD.
• Debug: use LA and probe SCLK, MOSI, MISO, CS to capture timing, CPOL/CPHA behavior.
""",
    "USB (FS/HS/SS) & USB-C": """
Minute guidance — USB
• Differential pair impedance control: target ~90Ω differential; keep pair separation consistent.
• Route SS pairs as matched-length differential pairs; avoid vias when possible.
• USB-C CC resistors and PD circuits must follow USB-C spec; improper CC wiring can result in undefined roles.
• Protect VBUS with a power switch / fuse and measure inrush for connectors.
• Debug: use USB protocol analyzer or check link with standard host tools. Oscilloscope probing on D+/D- or SS lanes helps for signal integrity issues.
""",
    "Ethernet (RGMII/SPI/SGMII/MII/RMII)": """
Minute guidance — Ethernet PHY interfaces
• RGMII/SGMII have strict timing; follow vendor routing and AC coupling instructions.
• Keep magnetics near RJ45 and separate the PHY to connector routing from the rest of the board.
• Make sure REFCLK and clock domains are correctly tied or buffered as specified.
• MDIO requires pull-ups and proper management via firmware.
• Debug: use PHY loopback, MDIO reads to validate PHY ID and status, and Ethernet testers for link integrity.
""",
    "PCIe": """
Minute guidance — PCIe
• Differential pair impedance and length matching are critical; follow board vendor IBIS/PCB rules.
• AC coupling cap placement and value: follow device datasheet (many vendors specify).
• Implement proper power sequencing for PERST#, PERST deassert timing, and PCIe AUX supplies.
• Debug: use PCIe link training/status registers and scope on REFCLK/lane pairs for signal integrity.
""",
    # other guidance entries can be added similarly...
}

# ---------- UI ----------
st.title("✨ Schematic Checklist Generator — Detailed Interfaces")
st.write("Enter/pick an interface to generate a minute-level schematic checklist. Toggle 'Show guidance' to view practical how-to notes.")

col1, col2 = st.columns([2,1])
with col1:
    interface_input = st.text_input("Interface name (type or pick preset)", value="I2C")
    preset_choice = st.selectbox("Or choose a preset", ["-- none --"] + sorted(PRESETS.keys()))
    if preset_choice != "-- none --":
        interface = preset_choice
    else:
        interface = interface_input.strip() or "Custom"

with col2:
    include_advanced = st.checkbox("Include advanced/common checks", value=True)
    show_guidance = st.checkbox("Show minute-level guidance for interface", value=True)
    include_power_checks = st.checkbox("Include power/decoupling checks", value=True)

# build base items
if interface in PRESETS:
    base_items = PRESETS[interface].copy()
else:
    base_items = [
        f"{interface} signals assigned and labelled",
        "Power rails and voltage domains documented",
        "Decoupling and bulk capacitance planned",
        "Connector pinout and mechanical constraints checked",
        "ESD protection for external connections",
        "Signal direction and default states documented",
    ]

# optional extra add-ons heuristics
extra_ui = st.expander("Optional add-ons (choose any)")
if "ethernet" in interface.lower() or "rgmii" in interface.lower() or "sgmii" in interface.lower():
    chk = st.checkbox("Include PHY/magnetics specifics", value=True)
    if chk:
        base_items += [
            "PHY reset and strap pins documented",
            "Magnetics footprint matched to PHY and connector",
            "Ethernet LED nets assigned and resistors added",
        ]
if "pci" in interface.lower():
    chk = st.checkbox("Include lane mapping + clock", value=True)
    if chk:
        base_items += [
            "PCIe lane mapping and orientation documented",
            "REFCLK routing and coupling correct",
        ]
if "usb" in interface.lower() or "usb-c" in interface.lower():
    chk = st.checkbox("Include USB Power & PD checks", value=True)
    if chk:
        base_items += [
            "VBUS overcurrent / inrush protection included",
            "CC resistors and PD controller wiring checked",
        ]

# allow adding custom items
st.markdown("### Edit & add custom checklist items")
custom_items = st.text_area("Add custom items (one per line)", value="", placeholder="e.g. Add series resistor on SCL")

# Build final checklist
checklist = []
idx = 1
for it in base_items:
    checklist.append({"#": idx, "Item": it, "Category": "Interface-specific", "Required": True, "Notes": ""})
    idx += 1

# include advanced/common checks
ADVANCED_COMMON = [
    "Decoupling capacitors: values and placement near power pins",
    "Bulk capacitor placement and ESR considerations",
    "Power sequencing and reset circuits designed",
    "Thermal reliefs and thermal vias for hot ICs",
    "ESD and surge protection for external connectors",
    "Signal integrity: length matching, controlled impedance",
    "Connector mechanical / keepout areas documented",
    "Design for testability (testpoints, JTAG, probe points)",
]
if include_advanced:
    for it in ADVANCED_COMMON:
        checklist.append({"#": idx, "Item": it, "Category": "Advanced/Common", "Required": True, "Notes": ""})
        idx += 1

# power checks
if include_power_checks:
    power_checks = [
        "Power plane split and return paths checked",
        "Power decoupling placement near each IC",
        "Voltage regulators and enable pins documented",
    ]
    for it in power_checks:
        checklist.append({"#": idx, "Item": it, "Category": "Power", "Required": True, "Notes": ""})
        idx += 1

# add custom items
if custom_items.strip():
    for line in custom_items.splitlines():
        text = line.strip()
        if text:
            checklist.append({"#": idx, "Item": text, "Category": "Custom", "Required": True, "Notes": ""})
            idx += 1

# Present checklist as editable dataframe
df = pd.DataFrame(checklist)
st.markdown(f"### Generated checklist for **{interface}** ({len(df)} items)")
edited = st.experimental_data_editor(df, num_rows="dynamic", use_container_width=True)

# Guidance display
if show_guidance:
    st.markdown("### Minute-level guidance / how to use")
    guidance_text = GUIDANCE.get(interface, None)
    if guidance_text:
        st.markdown(guidance_text)
    else:
        st.markdown(f"No prewritten guidance for **{interface}** — here's a general checklist of how to use the generated items:\n\n"
                    "- Review each item and mark 'Required' as needed.\n"
                    "- For each signal: verify direction, voltage domain, and add level-shifter if needed.\n"
                    "- For each high-speed interface: check controlled impedance, pair matching, and vendor layout notes.\n"
                    "- Add testpoints for critical nets and ensure decoupling close to power pins.\n"
                    "- Validate connector pinouts and mechanical keepouts.\n")

# Export
def convert_df_to_csv(df_in: pd.DataFrame) -> str:
    return df_in.to_csv(index=False)

csv = convert_df_to_csv(edited)
st.download_button(label="Download checklist as CSV", data=csv, file_name=f"{interface}_schematic_checklist.csv", mime="text/csv")

# Quick view
st.markdown("### Quick view (first 50 rows)")
st.table(edited[["#","Item","Category","Required","Notes"]].head(50))

st.markdown("---")
st.info("Tips:\n• Save commonly used custom items as presets in your repo.\n• Use the guidance paragraphs while doing schematic review or handoff to layout.\n\nIf you'd like, I can:\n- Add vendor-checked rules (e.g., exact AC coupling capacitor guidance from specific PHY/SoC datasheets),\n- Add an auto-parser to scan a datasheet and suggest a tailored checklist,\n- Export to Excel/PDF or add a printable layout optimized for review checklists.\n\nWhich feature should I add next? 💁‍♀️")
