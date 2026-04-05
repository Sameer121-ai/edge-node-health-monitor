import json
import os
import random
from datetime import datetime

DATA_FILE = "nodes.json"

def load_nodes():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_nodes(nodes):
    with open(DATA_FILE, "w") as f:
        json.dump(nodes, f, indent=2)

def add_node(node_id, site_name, region, device_type, model, ip_address, engineer):
    nodes = load_nodes()
    node = {
        "node_id": node_id,
        "site_name": site_name,
        "region": region,
        "device_type": device_type,
        "model": model,
        "ip_address": ip_address,
        "engineer": engineer,
        "status": "Online",
        "cpu_usage": 0.0,
        "memory_usage": 0.0,
        "port_utilization": 0.0,
        "power_consumption": 0.0,
        "temperature": 0.0,
        "alarms": [],
        "uptime_days": 0,
        "created_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    nodes.append(node)
    save_nodes(nodes)
    return node

def update_node_health(node_id, status, cpu_usage, memory_usage, port_utilization, power_consumption, temperature, uptime_days, alarms):
    nodes = load_nodes()
    for n in nodes:
        if n["node_id"] == node_id:
            n["status"] = status
            n["cpu_usage"] = cpu_usage
            n["memory_usage"] = memory_usage
            n["port_utilization"] = port_utilization
            n["power_consumption"] = power_consumption
            n["temperature"] = temperature
            n["uptime_days"] = uptime_days
            n["alarms"] = alarms
            n["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    save_nodes(nodes)

def delete_node(node_id):
    nodes = load_nodes()
    nodes = [n for n in nodes if n["node_id"] != node_id]
    save_nodes(nodes)

def get_health_status(cpu, memory, temperature):
    if cpu >= 90 or memory >= 90 or temperature >= 75:
        return "Critical"
    elif cpu >= 75 or memory >= 75 or temperature >= 65:
        return "Warning"
    else:
        return "Healthy"

def get_summary(nodes):
    total = len(nodes)
    online = len([n for n in nodes if n["status"] == "Online"])
    offline = len([n for n in nodes if n["status"] == "Offline"])
    degraded = len([n for n in nodes if n["status"] == "Degraded"])
    critical = len([n for n in nodes if get_health_status(n["cpu_usage"], n["memory_usage"], n["temperature"]) == "Critical"])
    warning = len([n for n in nodes if get_health_status(n["cpu_usage"], n["memory_usage"], n["temperature"]) == "Warning"])
    total_alarms = sum(len(n["alarms"]) for n in nodes)
    return {"total": total, "online": online, "offline": offline, "degraded": degraded, "critical": critical, "warning": warning, "total_alarms": total_alarms}
