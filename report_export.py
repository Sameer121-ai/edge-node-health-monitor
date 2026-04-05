import pandas as pd
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

def export_to_excel(nodes, filename="health_report.xlsx"):
    data = []
    for n in nodes:
        data.append({
            "Node ID": n["node_id"],
            "Site Name": n["site_name"],
            "Region": n["region"],
            "Device Type": n["device_type"],
            "Model": n["model"],
            "IP Address": n["ip_address"],
            "Engineer": n["engineer"],
            "Status": n["status"],
            "CPU Usage (%)": n["cpu_usage"],
            "Memory Usage (%)": n["memory_usage"],
            "Port Utilization (%)": n["port_utilization"],
            "Power (W)": n["power_consumption"],
            "Temperature (C)": n["temperature"],
            "Uptime (days)": n["uptime_days"],
            "Active Alarms": len(n["alarms"]),
            "Last Updated": n["last_updated"]
        })
    df = pd.DataFrame(data)
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Health Report", index=False)
    return filename

def export_to_pdf(nodes, filename="health_report.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []
    elements.append(Paragraph("Edge Node Health Monitor Report", styles["Title"]))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
    elements.append(Spacer(1, 12))
    headers = ["Node ID", "Site Name", "Status", "CPU (%)", "Memory (%)", "Port (%)", "Power (W)", "Temp (C)", "Alarms"]
    rows = [headers]
    for n in nodes:
        rows.append([n["node_id"], n["site_name"], n["status"], str(n["cpu_usage"]), str(n["memory_usage"]), str(n["port_utilization"]), str(n["power_consumption"]), str(n["temperature"]), str(len(n["alarms"]))])
    t = Table(rows, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    elements.append(t)
    doc.build(elements)
    return filename
