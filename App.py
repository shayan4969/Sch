# App.py
"""
Schematic Checklist Generator — Expanded & Streamlit-version safe
- Uses st.data_editor when available, falls back to st.experimental_data_editor
- If neither exists (very old streamlit), falls back to st.dataframe (read-only) with guidance.
"""

import streamlit as st
import pandas as pd
from io import StringIO

# ----------------- Helper: version-safe data editor -----------------
def open_data_editor(df: pd.DataFrame, **kwargs):
    """
    Return an editable dataframe using the available Streamlit API.
    Tries:
     1) st.data_editor (stable on newer Streamlit)
     2) st.experimental_data_editor (older experimental name)
     3) st.dataframe (read-only fallback)
    Returns the resulting dataframe (or the original if not editable).
    """
    # Prefer the stable name
    try:
        data_editor = getattr(st, "data_editor")
        return data_editor(df, **kwargs)
    except Exception:
        pass

    # Fallback to experimental name
    try:
        data_editor = getattr(st, "experimental_data_editor")
        return data_editor(df, **kwargs)
    except Exception:
        pass

    # Final fallback: show read-only and inform user
    st.warning(
        "Editable table UI not available in this Streamlit version. "
        "Showing read-only table. Consider upgrading Streamlit (pip install --upgrade streamlit)."
    )
    st.dataframe(df)
    return df

# ----------------- App metadata -----------------
st.set_page_config(page_title="Schematic Checklist Generator — Pro", layout="wide")
st.title("✨ Schematic Checklist Generator — Pro")
st.write("Generates minute-level checklist items and guidance for many interfaces. Editable and exportable. Version-safe data-editor included.")

# ----------------- Presets and Guidance -----------------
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
    "Ethernet": [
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
    "USB": [
        "D+/D- routed as high-speed differential pair (FS/HS)",
        "Differential impedance ~90Ω (diff); pair length matching",
        "Series resistors (22–27Ω) if recommended by vendor",
        "Vbus power handling: current limit / power switch on schematic",
        "ESD protection and VBUS surge protection",
        "USB-C CC pin pull-up/pull-down resistors per role (Src/Snk)",
        "SuperSpeed differential pairs: controlled impedance & routing",
        "Shield connection and ground for connector",
        "Power negotiation and VCONN handling if PD involved",
        "Testpoints for USB lines and VBUS sense",
    ],
    # add more presets as needed...
}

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

GUIDANCE = {
    "I2C": """
Minute guidance — I²C
• Pull-up selection: choose values based on bus capacitance and target speed.
  - For standard/fast-mode (100/400kbps) typical 2.2k–10k; for fast-mode plus (1Mb) use lower values.
• Place pull-ups close to bus origin (master) to get fastest rising edge.
• If multiple voltage domains, choose an appropriate level shifter (FET-based for open-drain).
• Use small series resistors (10–100Ω) for ESD/ringing control if lines are long.
• Debug: use logic analyzer on SDA/SCL and check ACK/NACK and clock stretching behavior.
""",
    "SPI": """
Minute guidance — SPI
• When multiple slaves share MISO, ensure only one drive at a time; add series protection on MISO.
• Series resistors (22–47Ω) near source help with ringing and reflections; avoid too large values for high speeds.
• For quad/dual SPI, carefully map IO mode differences and check software configuration.
• Decoupling: place 0.1µF and 1µF near each device VDD.
• Debug: use LA and probe SCLK, MOSI, MISO, CS to capture timing, CPOL/CPHA behavior.
""",
    "USB": """
Minute guidance — USB
• Differential pair impedance control: target ~90Ω differential; keep pair separation consistent.
• Route SS pairs as matched-length differential pairs; avoid vias when possible.
• USB-C CC resistors and PD circuits must follow USB-C spec; improper CC wiring can result in undefined roles.
• Protect VBUS with a power switch / fuse and measure inrush for connectors.
• Debug: use USB protocol analyzer or check link with standard host tools. Oscilloscope probing on D+/D- or SS lanes helps for SI issues.
""",
    "Ethernet": """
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
}

# ----------------- UI Controls -----------------
col1, col2 = st.columns([2, 1])
with col1:
    interface_input = st.text_input("Interface name (type or pick preset)", value="I2C")
    preset_choice = st.selectbox("Or choose a preset", ["-- none --"] + sorted(PRESETS.keys()))
    interface = preset_choice if preset_choice != "-- none --" else (interface_input.strip() or "Custom")

with col2:
    include_advanced = st.checkbox("Include advanced/common checks", value=True)
    show_guidance = st.checkbox("Show minute-level guidance for interface", value=True)
    include_power_checks = st.checkbox("Include power/decoupling checks", value=True)

# optional extras
extra = st.expander("Optional add-ons")
if "ethernet" in interface.lower() or "rgmii" in interface.lower() or "sgmii" in interface.lower():
    if extra.checkbox("Include PHY/magnetics specifics", value=True):
        extra_phy = [
            "PHY reset and strap pins documented",
            "Magnetics footprint matched to PHY and connector",
            "Ethernet LED nets assigned and resistors added",
        ]
    else:
        extra_phy = []
else:
    extra_phy = []

if "pci" in interface.lower():
    if extra.checkbox("Include PCIe lane mapping + REFCLK checks", value=True):
        extra_pcie = [
            "PCIe lane mapping and orientation documented",
            "REFCLK routing and coupling correct",
        ]
    else:
        extra_pcie = []
else:
    extra_pcie = []

# ----------------- Build Checklist -----------------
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

# extend with extras
base_items += extra_phy + extra_pcie

st.markdown("### Edit & add custom checklist items")
custom_items = st.text_area("Add custom items (one per line)", value="", placeholder="e.g. Add series resistor on SCL")

# assemble final checklist
checklist = []
idx = 1
for it in base_items:
    checklist.append({"#": idx, "Item": it, "Category": "Interface-specific", "Required": True, "Notes": ""})
    idx += 1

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

# If the editor returns an object with .to_dataframe() (some versions), normalize it:
try:
    # Some streamlit data editor returns a DataFrame-like object
    if hasattr(edited, "to_dataframe"):
        edited_df = edited.to_dataframe()
    elif isinstance(edited, pd.DataFrame):
        edited_df = edited
    else:
        # best effort: try cast to DataFrame
        edited_df = pd.DataFrame(edited)
except Exception:
    edited_df = df.copy()

# ----------------- Guidance -----------------
if show_guidance:
    st.markdown("### Minute-level guidance / how to use")
    guidance_text = GUIDANCE.get(interface, None)
    if guidance_text:
        st.markdown(guidance_text)
    else:
        st.markdown(
            "- Review each item and mark 'Required' as needed.\n"
            "- For each signal: verify direction, voltage domain, and add level-shifter if needed.\n"
            "- For each high-speed interface: check controlled impedance, pair matching, and vendor layout notes.\n"
            "- Add testpoints for critical nets and ensure decoupling close to power pins.\n"
            "- Validate connector pinouts and mechanical keepouts.\n"
        )

# ----------------- Export -----------------
def convert_df_to_csv(df_in: pd.DataFrame) -> str:
    return df_in.to_csv(index=False)

csv = convert_df_to_csv(edited_df)
st.download_button(label="Download checklist as CSV", data=csv, file_name=f"{interface}_schematic_checklist.csv", mime="text/csv")

st.markdown("### Quick view (first 50 rows)")
st.table(edited_df[["#","Item","Category","Required","Notes"]].head(50))

st.markdown("---")
st.info(
    "Tips:\n"
    "• Save common presets in a repo for reuse.\n"
    "• Use guidance while doing schematic review or handoff to layout.\n"
    "• To enable full editable UI, upgrade Streamlit: pip install --upgrade streamlit"
)

# ----------------- End of App -----------------
