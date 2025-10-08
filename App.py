# App.py
"""
Schematic Checklist Generator — Dropdown + Extended High-Speed Interfaces
- Dropdown selection for interfaces with 'Custom' option
- Many additional high-speed interfaces included
- Streamlit-version safe data-editor wrapper
"""

import streamlit as st
import pandas as pd
from io import StringIO

# ----------------- Helper: version-safe data editor -----------------
def open_data_editor(df: pd.DataFrame, **kwargs):
    """
    Return an editable dataframe using the available Streamlit API.
    Tries:
     1) st.data_editor (stable)
     2) st.experimental_data_editor (older name)
     3) st.dataframe (read-only)
    """
    try:
        return getattr(st, "data_editor")(df, **kwargs)
    except Exception:
        pass
    try:
        return getattr(st, "experimental_data_editor")(df, **kwargs)
    except Exception:
        pass
    st.warning(
        "Editable table UI not available in this Streamlit version. "
        "Showing read-only table. Consider upgrading Streamlit (pip install --upgrade streamlit)."
    )
    st.dataframe(df)
    return df

# ----------------- App UI / metadata -----------------
st.set_page_config(page_title="Schematic Checklist — HS Interfaces", layout="wide")
st.title("✨ Schematic Checklist — High-Speed Interfaces (Dropdown)")
st.write("Pick an interface from the dropdown (or choose Custom). Minute-level checks + guidance included for many high-speed protocols.")

# ----------------- Presets: extended (high-speed + others) -----------------
PRESETS = {
    # Common / low-speed
    "I2C": [
        "SDA, SCL pins assigned, labelled & direction documented",
        "Pull-up resistor values selected for bus speed",
        "Pull-up resistor placement (close to master)",
        "Verify bus capacitance and select pull-up to meet rise time",
        "Series damping resistors on long lines (10–100Ω) if needed",
        "Level shifter if multiple IO voltages present",
        "ESD diodes near connector or external pins",
        "SCL clock stretching behavior documented and supported",
        "Address map & conflict check for all devices",
        "Testpoints for SDA/SCL and ground for oscilloscope probing",
    ],
    "SPI": [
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
    "UART": [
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

    # High-speed & serial links
    "PCIe Gen3/4/5/6": [
        "Lane mapping, orientation, and connector pinout validated",
        "Differential pair controlled impedance and spacing (target per vendor)",
        "Length matching per-lane within recommended skew (ps range)",
        "AC coupling capacitors (value & placement per datasheet)",
        "REFCLK configuration (SRIS vs common clock) documented",
        "PERST#, WAKE#, and power sequencing implemented",
        "Hot-plug and retention mechanics handled if applicable",
        "Connector keepouts, differential pair pairings and vias minimized",
        "JTAG/TEST pins and testpoints for bring-up and debug",
        "Power/thermal decoupling and via stitching for high-speed ICs",
    ],
    "CXL (Compute Express Link)": [
        "CXL mapping (type 1/2/3), PCIe compatibility checked",
        "Differential pair SI rules same as PCIe (follow CXL spec)",
        "Power rails and management signals verified",
        "AC coupling / common-mode handling per PHY datasheet",
        "Ensure firmware support for CXL device discovery",
        "Testpoints on lanes and reset/power-good signals",
    ],
    "NVMe over PCIe": [
        "Ensure PCIe lanes and controller mapping support NVMe bandwidth",
        "Power and thermal considerations for NVMe SSDs",
        "PCIe link training and endpoint enumeration tests planned",
        "Mechanical keepouts and connector strain relief verified",
        "Firmware/BIOS settings documented for NVMe boot if required",
    ],
    "USB 3.x / USB4": [
        "SuperSpeed differential pairs: controlled impedance & matched lengths",
        "SS series resistors and common-mode chokes as recommended",
        "USB-C CC resistors & PD controller wiring per spec",
        "VBUS power switch, current sense and inrush control",
        "Shield and connector ground wiring, EM protections",
        "SS lanes routing: minimize vias and maintain pair symmetry",
        "ESD / surge protection on connector and VBUS",
        "Testpoints for SS pairs, CC lines and VBUS sense",
    ],
    "Thunderbolt 3/4": [
        "Compatibility with USB-C/USB4 pinout verified",
        "High-speed lane routing per USB4/Thunderbolt spec",
        "Retimer / redriver placement per vendor recommendation",
        "Power delivery and sideband signals (SMBus/DP Alt Mode) handled",
        "Connector mechanical and shielding considerations",
        "ESD and surge protection for external ports",
    ],
    "DisplayPort / eDP (1.4 / 2.0)": [
        "Main link differential pairs controlled impedance and pair matching",
        "AUX channel and DDC (I2C) pull-ups present",
        "Link training lane count and max data rate accounted",
        "AC coupling per vendor guidance and common-mode chokes",
        "Panel power sequencing and backlight driver wiring",
        "Connector pinout, shield wiring and cable keepouts",
        "EDID/HPD wiring and pull-ups for DDC",
    ],
    "HDMI 2.x (TMDS / eARC)": [
        "TMDS pairs controlled impedance and pair matching",
        "CEC, DDC/I2C pull-ups and 5V sense wiring",
        "HDMI connector shield/ground handling",
        "Hot-plug detect (HPD) and EDID read paths",
        "eARC and audio return signal routing per spec",
    ],
    "10G/25G/40G/100G Ethernet (SerDes based)": [
        "SerDes lanes differential routing with strict impedance control",
        "Lane mapping, retimers/PHY and PMD modules footprint verified",
        "Common-mode chokes, magnetics (where applicable) and AC coupling",
        "Power domains for QSFP/QSFP-DD / SFP+ modules handled",
        "Thermal & airflow considerations for high-power modules",
        "MDIO management and module detect signals (MOD_DEF) wired",
        "Provision testpoints for SERDES lanes and reference clocks",
    ],
    "10/100/1000/2.5/5G Ethernet (MAC-PHY)": [
        "PHY interface chosen (RGMII/RMII/SGMII/SFI) and pins mapped",
        "Differential pair impedance and length matching",
        "Magnetics near RJ45 and common-mode choke placement",
        "MDIO/MDC and strap/power pins handled",
        "Connector LED nets and resistors added",
        "Isolation of PHY power domains and resets",
    ],
    "SATA / SAS": [
        "Differential pairs per SATA spec with controlled impedance",
        "Connector mapping and power pins (3.3V/5V) verified",
        "Hot-plug and activity detection wiring if required",
        "ESD and surge protection for external connectors",
        "PHY/reset pin sequencing and device power states",
    ],
    "MIPI CSI-2 / DSI (High-speed video)": [
        "Lane count and data rate selected (x1/x2/x4 lanes)",
        "D-PHY differential pair routing, AC coupling if required",
        "Lane length matching and skew limits followed",
        "Power sequencing for camera/serializer/PHY",
        "Common-mode choke and ESD protection near connector",
    ],
    "MIPI C-PHY / M-PHY": [
        "Verify PHY type and vendor recommended terminations",
        "Lane encoding/decoding constraints considered",
        "Power sequencing and decoupling per spec",
        "ESD and connector protection",
    ],
    "DDR4 / DDR5 (memory interfaces)": [
        "Address/command/control bus routing per JEDEC rules",
        "Data lane byte-lane length matching and fly-by/topology rules",
        "Impedance control for address and data groups",
        "VDD/VDDQ decoupling and power plane segmentation",
        "Termination resistor networks per memory controller spec",
        "Thermal considerations and keepout near memory arrays",
    ],
    "LPDDR4 / LPDDR5": [
        "Topology (point-to-point or multi-drop) per controller requirement",
        "Signal timing, ODT and calibration lines handled",
        "Power sequencing, VDD2/PLL/IO supplies managed",
        "Layout for CDC and termination per vendor notes",
    ],
    "HBM2 / HBM3 (stacked memory)": [
        "High-density routing in interposer/PCB per vendor rules",
        "Power delivery to stacks with many decoupling points",
        "Signal integrity for very high-speed channels (short lengths)",
        "Thermal and mechanical considerations for stack modules",
    ],
    "PCIe SerDes / Generic SerDes": [
        "SerDes transmitter/receiver impedance & common-mode handling",
        "Retimer/redriver & EQ settings considered",
        "Pair routing, skew, and length matching",
        "Testpoints for TX/RX lanes and reference clock",
    ],
    "UFS / eMMC / SDIO": [
        "High-speed signal routing for HS modes, impedance control",
        "Power sequencing for memory devices",
        "Card detect / write protect wiring",
        "ESD protection and connector routing",
    ],
    "CAN-FD / Automotive HS": [
        "CAN_H/CAN_L differential routing and impedance control",
        "120Ω termination at bus ends and bias network",
        "Common-mode choke where required",
        "Automotive-grade TVS diodes and surge protection",
        "Connector sealing and robustness considerations",
    ],
    "Audio (I2S / PDM / S/PDIF)": [
        "MCLK, LRCLK, SCLK, SD lines mapped and labelled",
        "Clock boundaries and jitter considerations",
        "Analog/digital ground separation and star ground",
        "Anti-aliasing filters for ADC inputs",
        "ESD on front panel connectors",
    ],
    "JTAG / Boundary Scan": [
        "TCK, TMS, TDI, TDO, TRST pins labelled & pull-ups/pull-downs",
        "TAP chain mapping and level shifting if required",
        "Test header footprint and isolation from other nets",
    ],
    "PMIC / Power management": [
        "All regulator outputs and enable pins documented",
        "Decoupling network at each regulator output (0.1uF + bulk)",
        "Power sequencing pins and wake/reset sequencing checked",
        "Thermal and current derating considered",
        "Power good (PG) signal routing and pull-ups/pull-downs",
    ],
    # Add more interfaces here if needed
}

# ----------------- Guidance snippets (for many HS interfaces) -----------------
GUIDANCE = {
    "PCIe Gen3/4/5/6": """
Minute guidance — PCIe (Gen3/4/5/6)
• Follow vendor PCB routing rules and IBIS/PHY recommendations.
• Ensure per-lane length matching within specified skew (picoseconds).
• Place AC coupling caps close to transmitters if required by the PHY.
• Implement correct PERST# timing and power sequencing.
• Provide testpoints and loopback headers for bring-up.
""",
    "USB 3.x / USB4": """
Minute guidance — USB3/USB4
• SuperSpeed pairs require ~90Ω differential impedance and close matching.
• Use recommended SS series resistors and common-mode chokes from vendors.
• USB-C PD and CC resistors must follow spec — wrong wiring breaks role detection.
• VBUS power path must protect against inrush and overcurrent.
""",
    "DDR4 / DDR5": """
Minute guidance — DDR
• Memory routing is very sensitive — use JEDEC and controller vendor routing guides.
• Address/command bus topologies (fly-by vs T-branch) must match DDR type.
• Tight length matching for byte-lanes and eye training calibration needed.
• Heavy decoupling near memory and VRM required.
""",
    "10G/25G/40G/100G Ethernet (SerDes based)": """
Minute guidance — High-speed Ethernet (25/40/100G)
• Use vendor-provided SERDES guidelines and PMD module datasheets.
• Place retimers or PMDs where required for channel insertion loss.
• Ensure module power rails and management signals (MOD_DEF) handled properly.
• Thermal management for optical/electrical modules is critical.
""",
    "HBM2 / HBM3": """
Minute guidance — HBM
• HBM requires careful high-density routing, often through interposer or co-packaged die.
• Power delivery and decoupling must be planned across stack layers.
• Thermal dissipation is critical — plan heatsinking and airflow.
""",
    # Additional snippets can be added similarly
}

# ----------------- UI Controls: dropdown + optional custom text -----------------
st.markdown("### Choose an interface")
preset_list = ["-- select preset --"] + sorted(PRESETS.keys())
interface_choice = st.selectbox("Interface preset (dropdown)", preset_list, index=0)

# If user wants to type a custom interface
use_custom = st.checkbox("Or use custom interface name (enable to type)", value=False)
if use_custom:
    custom_interface = st.text_input("Type custom interface name", value="CustomInterface")
    interface = custom_interface.strip() or "Custom"
else:
    if interface_choice == "-- select preset --":
        # default fallback
        st.info("Pick a preset from dropdown or enable 'custom' to type your interface.")
        interface = "Custom"
    else:
        interface = interface_choice

# Secondary options
col1, col2 = st.columns([2,1])
with col1:
    include_advanced = st.checkbox("Include advanced/common checks", value=True)
    include_power_checks = st.checkbox("Include power/decoupling checks", value=True)
with col2:
    show_guidance = st.checkbox("Show minute-level guidance", value=True)
    include_optional_extras = st.checkbox("Show optional add-ons (PHY/Retimer/etc)", value=True)

# Optional extras (simple heuristics)
optional_items = []
if include_optional_extras:
    if "ethernet" in interface.lower() or any(x in interface.lower() for x in ["10g","25g","40g","100g","serdes","ethernet"]):
        optional_items += [
            "Retimer / redriver footprint considered",
            "Module/module detect and management GPIOs wired",
            "Thermal sensor / fan header if module needs cooling",
        ]
    if "pci" in interface.lower() or "cxl" in interface.lower():
        optional_items += [
            "Slot detect / presence and PERST wiring checked",
            "Retention latch / mechanical keepout documented",
        ]
    if "usb" in interface.lower() or "thunderbolt" in interface.lower():
        optional_items += [
            "Connector orientation sense and CC wiring validated",
            "PD controller and VCONN handled if required",
        ]
    if "ddr" in interface.lower() or "lpddr" in interface.lower() or "hbm" in interface.lower():
        optional_items += [
            "Thermal headroom and heatsheigh keepouts planned",
            "Routing constraints/stackup rules documented for team",
        ]

# ----------------- Assemble checklist items -----------------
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

# merge optional items safely (avoid duplicates)
for it in optional_items:
    if it not in base_items:
        base_items.append(it)

st.markdown("### Edit & add custom checklist items")
custom_items = st.text_area("Add custom items (one per line)", value="", placeholder="e.g., Add series resistor on SCL")

# Build final checklist dataframe
checklist = []
idx = 1
for it in base_items:
    checklist.append({"#": idx, "Item": it, "Category": "Interface-specific", "Required": True, "Notes": ""})
    idx += 1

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

if include_power_checks:
    power_checks = [
        "Power plane split and return paths checked",
        "Power decoupling placement near each IC",
        "Voltage regulators and enable pins documented",
    ]
    for it in power_checks:
        checklist.append({"#": idx, "Item": it, "Category": "Power", "Required": True, "Notes": ""})
        idx += 1

if custom_items.strip():
    for line in custom_items.splitlines():
        text = line.strip()
        if text:
            checklist.append({"#": idx, "Item": text, "Category": "Custom", "Required": True, "Notes": ""})
            idx += 1

df = pd.DataFrame(checklist)

st.markdown(f"### Generated checklist for **{interface}** ({len(df)} items)")
edited = open_data_editor(df, num_rows="dynamic", use_container_width=True)

# Normalize returned object to a dataframe
try:
    if hasattr(edited, "to_dataframe"):
        edited_df = edited.to_dataframe()
    elif isinstance(edited, pd.DataFrame):
        edited_df = edited
    else:
        edited_df = pd.DataFrame(edited)
except Exception:
    edited_df = df.copy()

# ----------------- Guidance display -----------------
if show_guidance:
    st.markdown("### Minute-level guidance / how to use")
    guidance_text = GUIDANCE.get(interface, None)
    if guidance_text:
        st.markdown(guidance_text)
    else:
        st.markdown(
            "- Review each item and mark 'Required' as needed.\n"
            "- For high-speed interfaces: follow vendor-specific signal integrity and layout notes.\n"
            "- Add testpoints for critical nets and ensure decoupling close to power pins.\n"
            "- Validate connector pinouts and mechanical keepouts.\n"
        )

# ----------------- Export & Quick View -----------------
def convert_df_to_csv(df_in: pd.DataFrame) -> str:
    return df_in.to_csv(index=False)

csv = convert_df_to_csv(edited_df)
st.download_button(label="Download checklist as CSV", data=csv, file_name=f"{interface}_schematic_checklist.csv", mime="text/csv")

st.markdown("### Quick view (first 50 rows)")
st.table(edited_df[["#","Item","Category","Required","Notes"]].head(50))

st.markdown("---")
st.info(
    "Tips:\n"
    "• Use the dropdown to pick high-speed presets quickly.\n"
    "• Enable 'custom' to type special/rare interfaces.\n"
    "• Want vendor-calibrated checks (exact capacitor values, retimer placement)? Ask and I'll add vendor profiles."
)

# ----------------- End of App -----------------
