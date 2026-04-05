import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
from health_monitor import load_nodes, add_node, update_node_health, delete_node, get_summary, get_health_status
from report_export import export_to_excel, export_to_pdf

st.set_page_config(page_title="Edge Node Health Monitor", layout="wide")
st.title("Edge Node Health Monitor")
st.markdown("**Network Deployment Tools | Mohammad Sameeruddin**")
st.divider()

nodes = load_nodes()
summary = get_summary(nodes)

col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
col1.metric("Total Nodes", summary["total"])
col2.metric("Online", summary["online"])
col3.metric("Offline", summary["offline"])
col4.metric("Degraded", summary["degraded"])
col5.metric("Critical", summary["critical"])
col6.metric("Warning", summary["warning"])
col7.metric("Total Alarms", summary["total_alarms"])

st.divider()

tab1, tab2, tab3 = st.tabs(["Add Node", "Update Health", "View All"])

with tab1:
    st.header("Add Edge Node")
    col1, col2, col3 = st.columns(3)
    with col1:
        node_id = st.text_input("Node ID", value="NODE-TX-001")
        site_name = st.text_input("Site Name", value="Addison-TX-Edge-01")
        region = st.selectbox("Region", ["North America", "South America", "Europe", "Asia Pacific", "Middle East"])
    with col2:
        device_type = st.selectbox("Device Type", ["DWDM Terminal", "Edge Router", "Core Switch", "Optical Amplifier", "Metro Switch"])
        model = st.text_input("Model", value="Cisco NCS 2006")
        ip_address = st.text_input("Management IP", value="192.168.1.1")
    with col3:
        engineer = st.text_input("Engineer", value="Mohammad Sameeruddin")

    if st.button("Add Node", type="primary"):
        existing = [n["node_id"] for n in nodes]
        if node_id in existing:
            st.error("Node ID already exists!")
        else:
            add_node(node_id, site_name, region, device_type, model, ip_address, engineer)
            st.success(f"Node {node_id} added successfully!")
            st.rerun()

with tab2:
    st.header("Update Node Health")
    if not nodes:
        st.info("No nodes added yet!")
    else:
        node_ids = [n["node_id"] for n in nodes]
        selected_id = st.selectbox("Select Node", node_ids)
        selected = next((n for n in nodes if n["node_id"] == selected_id), None)

        if selected:
            st.markdown(f"**Site:** {selected['site_name']} | **Model:** {selected['model']} | **IP:** {selected['ip_address']}")
            st.divider()
            col1, col2, col3 = st.columns(3)
            with col1:
                status = st.selectbox("Status", ["Online", "Offline", "Degraded", "Maintenance"], index=["Online", "Offline", "Degraded", "Maintenance"].index(selected["status"]))
                cpu_usage = st.slider("CPU Usage (%)", 0.0, 100.0, float(selected["cpu_usage"]))
                memory_usage = st.slider("Memory Usage (%)", 0.0, 100.0, float(selected["memory_usage"]))
            with col2:
                port_utilization = st.slider("Port Utilization (%)", 0.0, 100.0, float(selected["port_utilization"]))
                power_consumption = st.number_input("Power Consumption (W)", min_value=0.0, max_value=5000.0, value=float(selected["power_consumption"]))
                temperature = st.number_input("Temperature (C)", min_value=0.0, max_value=100.0, value=float(selected["temperature"]))
            with col3:
                uptime_days = st.number_input("Uptime (days)", min_value=0, max_value=3650, value=int(selected["uptime_days"]))
                alarms_input = st.text_area("Active Alarms (one per line)", value="\n".join(selected["alarms"]))
                alarms = [a.strip() for a in alarms_input.split("\n") if a.strip()]

            health = get_health_status(cpu_usage, memory_usage, temperature)
            if health == "Critical":
                st.error(f"Health Status: {health}")
            elif health == "Warning":
                st.warning(f"Health Status: {health}")
            else:
                st.success(f"Health Status: {health}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Update", type="primary"):
                    update_node_health(selected_id, status, cpu_usage, memory_usage, port_utilization, power_consumption, temperature, uptime_days, alarms)
                    st.success(f"Node {selected_id} updated!")
                    st.rerun()
            with col2:
                if st.button("Delete", type="secondary"):
                    delete_node(selected_id)
                    st.success(f"Node {selected_id} deleted!")
                    st.rerun()

with tab3:
    st.header("All Edge Nodes")
    if not nodes:
        st.info("No nodes added yet!")
    else:
        col1, col2 = st.columns(2)
        with col1:
            status_filter = st.selectbox("Filter by Status", ["All", "Online", "Offline", "Degraded", "Maintenance"])
        with col2:
            health_filter = st.selectbox("Filter by Health", ["All", "Healthy", "Warning", "Critical"])

        filtered = nodes
        if status_filter != "All":
            filtered = [n for n in filtered if n["status"] == status_filter]
        if health_filter != "All":
            filtered = [n for n in filtered if get_health_status(n["cpu_usage"], n["memory_usage"], n["temperature"]) == health_filter]

        for n in filtered:
            health = get_health_status(n["cpu_usage"], n["memory_usage"], n["temperature"])
            with st.expander(f"{n['node_id']} — {n['site_name']} — {n['status']} — {health}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Device Type:** {n['device_type']}")
                    st.write(f"**Model:** {n['model']}")
                    st.write(f"**IP Address:** {n['ip_address']}")
                    st.write(f"**Engineer:** {n['engineer']}")
                with col2:
                    st.write(f"**CPU Usage:** {n['cpu_usage']}%")
                    st.progress(int(n["cpu_usage"]))
                    st.write(f"**Memory Usage:** {n['memory_usage']}%")
                    st.progress(int(n["memory_usage"]))
                    st.write(f"**Port Utilization:** {n['port_utilization']}%")
                    st.progress(int(n["port_utilization"]))
                with col3:
                    st.write(f"**Power:** {n['power_consumption']}W")
                    st.write(f"**Temperature:** {n['temperature']}C")
                    st.write(f"**Uptime:** {n['uptime_days']} days")
                    if n["alarms"]:
                        st.error(f"**Alarms ({len(n['alarms'])}):** {', '.join(n['alarms'])}")

        st.divider()
        st.header("Health Overview")
        col1, col2 = st.columns(2)
        with col1:
            if filtered:
                fig, ax = plt.subplots(figsize=(5, 4))
                status_counts = {}
                for n in filtered:
                    status_counts[n["status"]] = status_counts.get(n["status"], 0) + 1
                ax.pie(status_counts.values(), labels=status_counts.keys(), autopct="%1.1f%%", colors=["#55efc4", "#ff7675", "#fdcb6e", "#74b9ff"])
                ax.set_title("Node Status Distribution")
                st.pyplot(fig)
                plt.close()
        with col2:
            if filtered:
                fig2, ax2 = plt.subplots(figsize=(5, 4))
                ax2.bar([n["node_id"] for n in filtered], [n["cpu_usage"] for n in filtered], color="#74b9ff", label="CPU")
                ax2.bar([n["node_id"] for n in filtered], [n["memory_usage"] for n in filtered], color="#fdcb6e", label="Memory", alpha=0.7)
                ax2.axhline(y=90, color="red", linestyle="--", label="Critical (90%)")
                ax2.axhline(y=75, color="orange", linestyle="--", label="Warning (75%)")
                ax2.set_xlabel("Node ID")
                ax2.set_ylabel("Usage (%)")
                ax2.set_title("CPU & Memory Usage")
                ax2.legend()
                ax2.grid(True, alpha=0.3)
                st.pyplot(fig2)
                plt.close()

        st.divider()
        st.header("Download Reports")
        col1, col2 = st.columns(2)
        with col1:
            excel_file = export_to_excel(filtered)
            with open(excel_file, "rb") as f:
                st.download_button(label="Download Excel Report", data=f, file_name="health_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        with col2:
            pdf_file = export_to_pdf(filtered)
            with open(pdf_file, "rb") as f:
                st.download_button(label="Download PDF Report", data=f, file_name="health_report.pdf", mime="application/pdf")
