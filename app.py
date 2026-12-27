import streamlit as st
import pandas as pd
import json
import time
import random

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Ceragon NMS Auto-Fetch & State-Wise Topology",
    page_icon="📡",
    layout="wide"
)

# ---------------- HEADER ----------------
st.title("📡 Ceragon NMS — Automated Node Discovery & State-Wise Topology")
st.caption("Dedicated Single-Vendor EMS/NMS Lab Demo (Dummy Data) | Powered by Neelam Technologies")

st.info(
    "🔒 **Note:** This interactive demo simulates SNMPv3/CLI auto-discovery on a dedicated **Ceragon NMS** "
    "server using synthetic lab data across **Madhya Pradesh (MP), Uttar Pradesh (UP), and Maharashtra (MH)** "
    "to comply with telecom NDA and network security policies."
)

# ---------------- SAMPLE DATA GENERATOR (CERAGON ONLY, STATE-WISE) ----------------
def get_sample_subnet_data():
    return pd.DataFrame([
        # --- Madhya Pradesh (MP) ---
        {"State": "MP", "IP_Address": "10.120.14.1", "Node_ID": "MP-IND-HUB-01", "Vendor": "Ceragon", "Model": "IP-20N", "Freq_GHz": 15, "Role": "HUB", "Parent_Node": "MP-CORE-AGG-01", "Status": "Pending"},
        {"State": "MP", "IP_Address": "10.120.14.2", "Node_ID": "MP-IND-RLY-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 15, "Role": "RELAY", "Parent_Node": "MP-IND-HUB-01", "Status": "Pending"},
        {"State": "MP", "IP_Address": "10.120.14.3", "Node_ID": "MP-IND-TAIL-01", "Vendor": "Ceragon", "Model": "IP-20S", "Freq_GHz": 18, "Role": "TAIL", "Parent_Node": "MP-IND-RLY-01", "Status": "Pending"},
        {"State": "MP", "IP_Address": "10.120.14.4", "Node_ID": "MP-BPL-TAIL-02", "Vendor": "Ceragon", "Model": "IP-50E", "Freq_GHz": 80, "Role": "TAIL", "Parent_Node": "MP-IND-HUB-01", "Status": "Pending"},
        {"State": "MP", "IP_Address": "10.120.14.5", "Node_ID": "MP-GWL-UNKN-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 13, "Role": "TAIL", "Parent_Node": "MP-GWL-MISS-99", "Status": "Pending"},

        # --- Uttar Pradesh (UP) ---
        {"State": "UP", "IP_Address": "10.130.22.1", "Node_ID": "UP-LKO-HUB-01", "Vendor": "Ceragon", "Model": "IP-20N", "Freq_GHz": 13, "Role": "HUB", "Parent_Node": "UP-CORE-AGG-01", "Status": "Pending"},
        {"State": "UP", "IP_Address": "10.130.22.2", "Node_ID": "UP-LKO-RLY-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 15, "Role": "RELAY", "Parent_Node": "UP-LKO-HUB-01", "Status": "Pending"},
        {"State": "UP", "IP_Address": "10.130.22.3", "Node_ID": "UP-KNP-TAIL-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 18, "Role": "TAIL", "Parent_Node": "UP-LKO-RLY-01", "Status": "Pending"},
        {"State": "UP", "IP_Address": "10.130.22.4", "Node_ID": "UP-VNS-TAIL-02", "Vendor": "Ceragon", "Model": "IP-20S", "Freq_GHz": 15, "Role": "TAIL", "Parent_Node": "UP-LKO-HUB-01", "Status": "Pending"},

        # --- Maharashtra (MH) ---
        {"State": "MH", "IP_Address": "10.140.35.1", "Node_ID": "MH-PUN-HUB-01", "Vendor": "Ceragon", "Model": "IP-20N", "Freq_GHz": 15, "Role": "HUB", "Parent_Node": "MH-CORE-AGG-01", "Status": "Pending"},
        {"State": "MH", "IP_Address": "10.140.35.2", "Node_ID": "MH-PUN-RLY-01", "Vendor": "Ceragon", "Model": "IP-20C", "Freq_GHz": 18, "Role": "RELAY", "Parent_Node": "MH-PUN-HUB-01", "Status": "Pending"},
        {"State": "MH", "IP_Address": "10.140.35.3", "Node_ID": "MH-NGP-TAIL-01", "Vendor": "Ceragon", "Model": "IP-50E", "Freq_GHz": 80, "Role": "TAIL", "Parent_Node": "MH-PUN-RLY-01", "Status": "Pending"},
        {"State": "MH", "IP_Address": "10.140.35.4", "Node_ID": "MH-MUM-TAIL-02", "Vendor": "Ceragon", "Model": "IP-20S", "Freq_GHz": 18, "Role": "TAIL", "Parent_Node": "MH-PUN-HUB-01", "Status": "Pending"},
    ])

# ---------------- SIDEBAR CONTROLS ----------------
st.sidebar.header("⚙️ Ceragon NMS Configuration")
discovery_mode = st.sidebar.radio(
    "Select Input Source:",
    ["Use Sample Ceragon Subnet (MP/UP/MH)", "Upload Custom CSV"]
)

snmp_version = st.sidebar.selectbox("Simulated Protocol", ["SNMPv3 (AuthPriv)", "SNMPv2c", "SSH / NETCONF"])
state_filter = st.sidebar.multiselect(
    "Filter States to Poll:",
    options=["MP", "UP", "MH"],
    default=["MP", "UP", "MH"]
)
timeout_sec = st.sidebar.slider("Node Polling Timeout (sec)", 1, 5, 2)

input_df = None
if discovery_mode == "Upload Custom CSV":
    uploaded_file = st.sidebar.file_uploader("Upload Ceragon Node CSV", type=["csv"])
    st.sidebar.caption("Required columns: State, IP_Address, Node_ID, Vendor, Model, Freq_GHz, Role, Parent_Node")
    if uploaded_file is not None:
        input_df = pd.read_csv(uploaded_file)
else:
    raw_df = get_sample_subnet_data()
    if state_filter:
        input_df = raw_df[raw_df["State"].isin(state_filter)].reset_index(drop=True)
    else:
        st.warning("Please select at least one state from the sidebar.")

# ---------------- MAIN WORKSPACE ----------------
if input_df is not None and not input_df.empty:
    st.subheader("1️⃣ Target Ceragon Node Queue")
    st.dataframe(input_df, use_container_width=True)

    run_btn = st.button("🚀 Start Auto-Fetch & Build State-Wise Topology", type="primary")

    if run_btn:
        st.subheader("2️⃣ Live Discovery Progress")
        progress_bar = st.progress(0)
        status_text = st.empty()

        discovered_rows = []
        core_nodes = {"MP-CORE-AGG-01", "UP-CORE-AGG-01", "MH-CORE-AGG-01"}
        valid_node_ids = set(input_df["Node_ID"].tolist()) | core_nodes
        total = len(input_df)

        for idx, row in input_df.iterrows():
            status_text.text(f"[{row['State']}] Polling {row['IP_Address']} ({row['Node_ID']} - Ceragon {row['Model']}) via {snmp_version}...")
            time.sleep(0.25)  # Simulated network latency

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
                "State": row["State"],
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

        status_text.success("✅ Auto-Fetch & State-Wise Topology Validation Complete!")
        result_df = pd.DataFrame(discovered_rows)
        st.session_state["result_df"] = result_df

    # ---------------- RESULTS & STATE-WISE TOPOLOGY VIEW ----------------
    if "result_df" in st.session_state and "State" in st.session_state["result_df"].columns:
        res = st.session_state["result_df"]

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Polled", len(res))
        col2.metric("States Covered", res["State"].nunique())
        col3.metric("Upload Ready", int(res["Upload_Ready"].sum()))
        col4.metric("Orphan / Errors", int((~res["Upload_Ready"]).sum()))

        st.subheader("3️⃣ Discovered Ceragon Telemetry & Validation Status")
        st.dataframe(res, use_container_width=True)

        # State-Wise Topology Trees
        st.subheader("4️⃣ State-Wise Auto-Mapped Topology (Ceragon NMS Preview)")
        state_full_names = {
            "MP": "Madhya Pradesh (MP)",
            "UP": "Uttar Pradesh (UP)",
            "MH": "Maharashtra (MH)"
        }

        states_present = list(res["State"].unique())
        tabs = st.tabs([state_full_names.get(s, s) for s in states_present])

        for tab, st_code in zip(tabs, states_present):
            with tab:
                st_df = res[res["State"] == st_code]
                core_name = f"{st_code}-CORE-AGG-01"
                tree_lines = [f"🌐 {core_name} ({state_full_names.get(st_code, st_code)} Aggregation Core)"]

                hubs = st_df[st_df["Parent_Node"] == core_name]
                for _, h in hubs.iterrows():
                    tree_lines.append(f"├── 🏢 {h['Node_ID']} [Ceragon {h['Model']} | {h['Freq_GHz']} GHz | {h['RSL_dBm']} dBm]")
                    children = st_df[st_df["Parent_Node"] == h["Node_ID"]]
                    for _, c in children.iterrows():
                        tree_lines.append(f"│   ├── 📶 {c['Node_ID']} ({c['Role']}) [Ceragon {c['Model']} | {c['RSL_dBm']} dBm]")
                        grand_children = st_df[st_df["Parent_Node"] == c["Node_ID"]]
                        for _, gc in grand_children.iterrows():
                            tree_lines.append(f"│   │   └── 📡 {gc['Node_ID']} ({gc['Role']}) [Ceragon {gc['Model']} | {gc['RSL_dBm']} dBm]")

                orphans = st_df[~st_df["Upload_Ready"]]
                if not orphans.empty:
                    tree_lines.append("")
                    tree_lines.append(f"⚠️ UNMAPPED / ORPHAN NODES IN {st_code} (Needs Manual Review):")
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
                label="⬇️ Download Ceragon NMS Import CSV (Valid Nodes Only)",
                data=csv_data,
                file_name="ceragon_nms_statewise_topology.csv",
                mime="text/csv"
            )
        with d_col2:
            json_data = json.dumps(ready_df.to_dict(orient="records"), indent=2)
            st.download_button(
                label="⬇️ Download Ceragon NMS Import JSON Payload",
                data=json_data,
                file_name="ceragon_nms_statewise_topology.json",
                mime="application/json"
            )
