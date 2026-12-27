import streamlit as st
import pandas as pd
import json
import time
import random

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NMS Auto-Fetch & Topology Uploader",
    page_icon="📡",
    layout="wide"
)

# ---------------- HEADER ----------------
st.title("📡 Automated NMS Node Discovery & Topology Uploader")
st.caption("Simulated Lab Environment (Dummy Data) | MW/UBR Backhaul Automation Demo — Powered by Neelam Technologies")

st.info(
    "🔒 **Note:** This interactive demo simulates SNMP/CLI auto-discovery and NMS topology mapping "
    "using synthetic lab data to comply with telecom NDA and network security policies."
)

# ---------------- SAMPLE DATA GENERATOR ----------------
def get_sample_subnet_data():
    return pd.DataFrame([
        {"IP_Address": "10.120.14.1", "Node_ID": "MP-IND-HUB-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 15, "Role": "HUB", "Parent_Node": "CORE-AGG-01", "Status": "Pending"},
        {"IP_Address": "10.120.14.2", "Node_ID": "MP-IND-RLY-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 15, "Role": "RELAY", "Parent_Node": "MP-IND-HUB-01", "Status": "Pending"},
        {"IP_Address": "10.120.14.3", "Node_ID": "MP-IND-TAIL-01", "Vendor": "Aviat", "Model": "WTM-4200", "Freq_GHz": 18, "Role": "TAIL", "Parent_Node": "MP-IND-RLY-01", "Status": "Pending"},
        {"IP_Address": "10.120.14.4", "Node_ID": "MP-IND-TAIL-02", "Vendor": "Cambium", "Model": "PTP-850S", "Freq_GHz": 5.8, "Role": "TAIL", "Parent_Node": "MP-IND-RLY-01", "Status": "Pending"},
        {"IP_Address": "10.120.14.5", "Node_ID": "MP-IND-HUB-02", "Vendor": "Huawei", "Model": "RTN-950A", "Freq_GHz": 13, "Role": "HUB", "Parent_Node": "CORE-AGG-01", "Status": "Pending"},
        {"IP_Address": "10.120.14.6", "Node_ID": "MP-IND-TAIL-03", "Vendor": "Huawei", "Model": "RTN-950A", "Freq_GHz": 13, "Role": "TAIL", "Parent_Node": "MP-IND-HUB-02", "Status": "Pending"},
        {"IP_Address": "10.120.14.7", "Node_ID": "MP-IND-UNKN-01", "Vendor": "Cambium", "Model": "ePMP-3000", "Freq_GHz": 5.8, "Role": "TAIL", "Parent_Node": "MP-IND-MISS-99", "Status": "Pending"},
    ])

# ---------------- SIDEBAR CONTROLS ----------------
st.sidebar.header("⚙️ Discovery Configuration")
discovery_mode = st.sidebar.radio(
    "Select Input Source:",
    ["Use Sample MW/UBR Subnet (Lab)", "Upload Custom CSV"]
)

snmp_version = st.sidebar.selectbox("Simulated Protocol", ["SNMPv3 (AuthPriv)", "SNMPv2c", "SSH / NETCONF"])
timeout_sec = st.sidebar.slider("Node Polling Timeout (sec)", 1, 5, 2)

input_df = None
if discovery_mode == "Upload Custom CSV":
    uploaded_file = st.sidebar.file_uploader("Upload IP/Node CSV", type=["csv"])
    st.sidebar.caption("Required columns: IP_Address, Node_ID, Vendor, Model, Freq_GHz, Role, Parent_Node")
    if uploaded_file is not None:
        input_df = pd.read_csv(uploaded_file)
else:
    input_df = get_sample_subnet_data()

# ---------------- MAIN WORKSPACE ----------------
if input_df is not None:
    st.subheader("1️⃣ Target Node Queue")
    st.dataframe(input_df, use_container_width=True)

    run_btn = st.button("🚀 Start Auto-Fetch & Validate Topology", type="primary")

    if run_btn:
        st.subheader("2️⃣ Live Discovery Progress")
        progress_bar = st.progress(0)
        status_text = st.empty()

        discovered_rows = []
        valid_node_ids = set(input_df["Node_ID"].tolist()) | {"CORE-AGG-01"}
        total = len(input_df)

        for idx, row in input_df.iterrows():
            status_text.text(f"Polling {row['IP_Address']} ({row['Node_ID']}) via {snmp_version}...")
            time.sleep(0.35)  # Simulated network latency

            # Simulated fetched telemetry
            rsl_dbm = round(random.uniform(-48.0, -32.0), 1)
            tx_power = random.choice([18, 20, 22, 24])
            link_status = "Reachable"

            # Topology validation check
            if row["Parent_Node"] in valid_node_ids:
                topo_status = "Valid Hierarchy"
                upload_ready = True
            else:
                topo_status = "Orphan Node (Parent Missing)"
                upload_ready = False

            discovered_rows.append({
                "Node_ID": row["Node_ID"],
                "IP_Address": row["IP_Address"],
                "Vendor": row["Vendor"],
                "Model": row["Model"],
                "Freq_GHz": row["Freq_GHz"],
                "Role": row["Role"],
                "Parent_Node": row["Parent_Node"],
                "RSL_dBm": rsl_dbm,
                "Tx_Power_dBm": tx_power,
                "Reachability": link_status,
                "Topology_Check": topo_status,
                "Upload_Ready": upload_ready
            })

            progress_bar.progress(int(((idx + 1) / total) * 100))

        status_text.success("✅ Auto-Fetch & Topology Validation Complete!")
        result_df = pd.DataFrame(discovered_rows)
        st.session_state["result_df"] = result_df

    # ---------------- RESULTS & TOPOLOGY VIEW ----------------
    if "result_df" in st.session_state:
        res = st.session_state["result_df"]

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Polled", len(res))
        col2.metric("Upload Ready", int(res["Upload_Ready"].sum()))
        col3.metric("Orphan / Errors", int((~res["Upload_Ready"]).sum()))
        col4.metric("Avg RSL (dBm)", f"{res['RSL_dBm'].mean():.1f}")

        st.subheader("3️⃣ Discovered Node Telemetry & Topology Status")
        st.dataframe(res, use_container_width=True)

        # Visual Hierarchy Tree (Text Representation)
        st.subheader("4️⃣ Auto-Mapped Topology Tree (NMS Preview)")
        tree_lines = ["CORE-AGG-01 (Aggregation Core)"]
        hubs = res[res["Parent_Node"] == "CORE-AGG-01"]
        for _, h in hubs.iterrows():
            tree_lines.append(f"├── 🏢 {h['Node_ID']} [{h['Vendor']} {h['Model']} | {h['RSL_dBm']} dBm]")
            children = res[res["Parent_Node"] == h["Node_ID"]]
            for _, c in children.iterrows():
                tree_lines.append(f"│   ├── 📶 {c['Node_ID']} ({c['Role']}) [{c['Vendor']} | {c['RSL_dBm']} dBm]")
                grand_children = res[res["Parent_Node"] == c["Node_ID"]]
                for _, gc in grand_children.iterrows():
                    tree_lines.append(f"│   │   └── 📡 {gc['Node_ID']} ({gc['Role']}) [{gc['Vendor']} | {gc['RSL_dBm']} dBm]")

        orphans = res[~res["Upload_Ready"]]
        if not orphans.empty:
            tree_lines.append("")
            tree_lines.append("⚠️ UNMAPPED / ORPHAN NODES (Needs Manual Review):")
            for _, o in orphans.iterrows():
                tree_lines.append(f"└── ❌ {o['Node_ID']} (Missing Parent: {o['Parent_Node']})")

        st.code("\n".join(tree_lines), language="text")

        # ---------------- EXPORT / NMS UPLOAD ----------------
        st.subheader("5️⃣ Export NMS-Ready Import Files")
        ready_df = res[res["Upload_Ready"]].copy()

        d_col1, d_col2 = st.columns(2)
        with d_col1:
            csv_data = ready_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download NMS Import CSV (Valid Nodes Only)",
                data=csv_data,
                file_name="nms_topology_upload_ready.csv",
                mime="text/csv"
            )
        with d_col2:
            json_data = json.dumps(ready_df.to_dict(orient="records"), indent=2)
            st.download_button(
                label="⬇️ Download NMS Import JSON Payload",
                data=json_data,
                file_name="nms_topology_upload_ready.json",
                mime="application/json"
            )
