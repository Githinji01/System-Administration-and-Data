import pandas as pd
import numpy as np
import os
import json
from datetime import datetime, timedelta
import hashlib
import logging
from typing import List, Dict, Optional, Union

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ======================
# 1. SYSTEM ADMINISTRATION MANAGER
# ======================
class SystemAdministrationManager:
    def __init__(self, systems_data_path: str = "data/systems.csv"):
        self.systems_data_path = systems_data_path
        self.systems = self._load_systems_data()

    def _load_systems_data(self) -> pd.DataFrame:
        """Load or create sample systems data."""
        if not os.path.exists(self.systems_data_path):
            sample_data = {
                "system_id": ["SYS001", "SYS002", "SYS003"],
                "system_name": ["Core Banking", "Loan Management", "Customer Portal"],
                "status": ["Active", "Active", "Maintenance"],
                "last_maintenance": ["2024-09-15", "2024-09-20", "2024-09-10"],
                "uptime_percentage": [99.9, 98.5, 95.0],
                "admin_contact": ["admin1@bank.com", "admin2@bank.com", "admin3@bank.com"]
            }
            pd.DataFrame(sample_data).to_csv(self.systems_data_path, index=False)
        return pd.read_csv(self.systems_data_path)

    def check_system_health(self, system_id: Optional[str] = None) -> Dict:
        """Check the health status of a system or all systems."""
        if system_id:
            system_data = self.systems[self.systems["system_id"] == system_id]
            if system_data.empty:
                return {"error": f"System {system_id} not found."}
        else:
            system_data = self.systems

        health_status = {
            "total_systems": len(system_data),
            "active_systems": len(system_data[system_data["status"] == "Active"]),
            "maintenance_systems": len(system_data[system_data["status"] == "Maintenance"]),
            "avg_uptime": f"{system_data['uptime_percentage'].mean():.2f}%",
            "systems": []
        }

        for _, system in system_data.iterrows():
            health_status["systems"].append({
                "system_id": system["system_id"],
                "system_name": system["system_name"],
                "status": system["status"],
                "uptime": f"{system['uptime_percentage']}%",
                "last_maintenance": system["last_maintenance"]
            })

        return health_status

    def schedule_maintenance(self, system_id: str, maintenance_date: str, admin: str) -> Dict:
        """Schedule maintenance for a system."""
        system = self.systems[self.systems["system_id"] == system_id]
        if system.empty:
            return {"error": f"System {system_id} not found."}

        self.systems.loc[self.systems["system_id"] == system_id, ["status", "last_maintenance", "admin_contact"]] = \
            ["Maintenance", maintenance_date, admin]
        self.systems.to_csv(self.systems_data_path, index=False)

        return {
            "status": "Success",
            "system_id": system_id,
            "maintenance_date": maintenance_date,
            "admin": admin,
            "message": f"Maintenance scheduled for {system_id} on {maintenance_date}."
        }

    def generate_system_report(self) -> str:
        """Generate a report of all systems and their statuses."""
        report = "# System Administration Report\n"
        report += f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        report += "## System Health Overview\n"
        health_status = self.check_system_health()
        report += f"- Total Systems: {health_status['total_systems']}\n"
        report += f"- Active Systems: {health_status['active_systems']}\n"
        report += f"- Systems in Maintenance: {health_status['maintenance_systems']}\n"
        report += f"- Average Uptime: {health_status['avg_uptime']}\n\n"

        report += "## System Details\n"
        for system in health_status["systems"]:
            report += f"\n### {system['system_name']} ({system['system_id']})\n"
            report += f"- Status: {system['status']}\n"
            report += f"- Uptime: {system['uptime']}\n"
            report += f"- Last Maintenance: {system['last_maintenance']}\n"

        return report

# ======================
# 2. DATA INTEGRITY MANAGER
# ======================
class DataIntegrityManager:
    def __init__(self, data_logs_path: str = "data/data_logs.csv"):
        self.data_logs_path = data_logs_path
        self.data_logs = self._load_data_logs()

    def _load_data_logs(self) -> pd.DataFrame:
        """Load or create sample data logs."""
        if not os.path.exists(self.data_logs_path):
            sample_data = {
                "log_id": ["LOG001", "LOG002", "LOG003"],
                "data_source": ["Core Banking", "Loan Management", "Customer Portal"],
                "operation": ["Insert", "Update", "Delete"],
                "status": ["Success", "Success", "Failed"],
                "timestamp": ["2024-09-15 10:00", "2024-09-15 11:00", "2024-09-15 12:00"],
                "data_hash": [
                    hashlib.md5("SampleData1".encode()).hexdigest(),
                    hashlib.md5("SampleData2".encode()).hexdigest(),
                    hashlib.md5("SampleData3".encode()).hexdigest()
                ]
            }
            pd.DataFrame(sample_data).to_csv(self.data_logs_path, index=False)
        return pd.read_csv(self.data_logs_path)

    def log_data_operation(self, data_source: str, operation: str, data: str) -> Dict:
        """Log a data operation and generate a hash for integrity verification."""
        data_hash = hashlib.md5(data.encode()).hexdigest()
        new_log = pd.DataFrame([{
            "log_id": f"LOG{len(self.data_logs) + 1:03d}",
            "data_source": data_source,
            "operation": operation,
            "status": "Success",
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "data_hash": data_hash
        }])
        self.data_logs = pd.concat([self.data_logs, new_log], ignore_index=True)
        self.data_logs.to_csv(self.data_logs_path, index=False)

        return {
            "status": "Success",
            "log_id": new_log["log_id"].iloc[0],
            "data_source": data_source,
            "operation": operation,
            "data_hash": data_hash,
            "timestamp": new_log["timestamp"].iloc[0]
        }

    def verify_data_integrity(self, log_id: str, data: str) -> Dict:
        """Verify the integrity of data by comparing its hash with the logged hash."""
        log = self.data_logs[self.data_logs["log_id"] == log_id]
        if log.empty:
            return {"error": f"Log {log_id} not found."}

        current_hash = hashlib.md5(data.encode()).hexdigest()
        logged_hash = log["data_hash"].iloc[0]

        if current_hash == logged_hash:
            return {
                "status": "Success",
                "log_id": log_id,
                "data_source": log["data_source"].iloc[0],
                "operation": log["operation"].iloc[0],
                "integrity": "Verified",
                "message": "Data integrity confirmed."
            }
        else:
            return {
                "status": "Error",
                "log_id": log_id,
                "integrity": "Compromised",
                "message": "Data integrity check failed. Possible tampering detected."
            }

    def generate_integrity_report(self) -> str:
        """Generate a report of data integrity checks."""
        report = "# Data Integrity Report\n"
        report += f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        report += "## Data Operations Overview\n"
        report += f"- Total Logs: {len(self.data_logs)}\n"
        report += f"- Successful Operations: {len(self.data_logs[self.data_logs['status'] == 'Success'])}\n"
        report += f"- Failed Operations: {len(self.data_logs[self.data_logs['status'] == 'Failed'])}\n\n"

        report += "## Recent Data Operations\n"
        for _, log in self.data_logs.tail(5).iterrows():
            report += f"\n### {log['operation']} - {log['data_source']}\n"
            report += f"- Log ID: {log['log_id']}\n"
            report += f"- Timestamp: {log['timestamp']}\n"
            report += f"- Status: {log['status']}\n"
            report += f"- Data Hash: {log['data_hash']}\n"

        return report

# ======================
# 3. WORKFLOW AUTOMATION MANAGER
# ======================
class WorkflowAutomationManager:
    def __init__(self, workflows_data_path: str = "data/workflows.csv"):
        self.workflows_data_path = workflows_data_path
        self.workflows = self._load_workflows_data()

    def _load_workflows_data(self) -> pd.DataFrame:
        """Load or create sample workflows data."""
        if not os.path.exists(self.workflows_data_path):
            sample_data = {
                "workflow_id": ["WF001", "WF002", "WF003"],
                "workflow_name": ["Loan Approval", "Account Opening", "Transaction Processing"],
                "status": ["Active", "Active", "Pending"],
                "steps": [5, 7, 3],
                "completion_time_minutes": [30, 45, 15],
                "error_rate": [0.01, 0.05, 0.0]
            }
            pd.DataFrame(sample_data).to_csv(self.workflows_data_path, index=False)
        return pd.read_csv(self.workflows_data_path)

    def monitor_workflow_status(self, workflow_id: Optional[str] = None) -> Dict:
        """Monitor the status of a workflow or all workflows."""
        if workflow_id:
            workflow_data = self.workflows[self.workflows["workflow_id"] == workflow_id]
            if workflow_data.empty:
                return {"error": f"Workflow {workflow_id} not found."}
        else:
            workflow_data = self.workflows

        status = {
            "total_workflows": len(workflow_data),
            "active_workflows": len(workflow_data[workflow_data["status"] == "Active"]),
            "pending_workflows": len(workflow_data[workflow_data["status"] == "Pending"]),
            "avg_completion_time": f"{workflow_data['completion_time_minutes'].mean():.2f} mins",
            "avg_error_rate": f"{workflow_data['error_rate'].mean() * 100:.2f}%",
            "workflows": []
        }

        for _, workflow in workflow_data.iterrows():
            status["workflows"].append({
                "workflow_id": workflow["workflow_id"],
                "workflow_name": workflow["workflow_name"],
                "status": workflow["status"],
                "steps": workflow["steps"],
                "completion_time": f"{workflow['completion_time_minutes']} mins",
                "error_rate": f"{workflow['error_rate'] * 100:.2f}%"
            })

        return status

    def identify_workflow_bottlenecks(self, threshold_error_rate: float = 0.05) -> List[Dict]:
        """Identify workflows with high error rates or long completion times."""
        bottlenecks = []
        for _, workflow in self.workflows.iterrows():
            if workflow["error_rate"] > threshold_error_rate or workflow["completion_time_minutes"] > 30:
                bottlenecks.append({
                    "workflow_id": workflow["workflow_id"],
                    "workflow_name": workflow["workflow_name"],
                    "completion_time": f"{workflow['completion_time_minutes']} mins",
                    "error_rate": f"{workflow['error_rate'] * 100:.2f}%",
                    "issue": "High error rate" if workflow["error_rate"] > threshold_error_rate else "Long completion time"
                })
        return bottlenecks

    def optimize_workflow(self, workflow_id: str, new_steps: int, new_completion_time: int) -> Dict:
        """Optimize a workflow by updating its steps and completion time."""
        workflow = self.workflows[self.workflows["workflow_id"] == workflow_id]
        if workflow.empty:
            return {"error": f"Workflow {workflow_id} not found."}

        self.workflows.loc[self.workflows["workflow_id"] == workflow_id, ["steps", "completion_time_minutes"]] = \
            [new_steps, new_completion_time]
        self.workflows.to_csv(self.workflows_data_path, index=False)

        return {
            "status": "Success",
            "workflow_id": workflow_id,
            "new_steps": new_steps,
            "new_completion_time": f"{new_completion_time} mins",
            "message": f"Workflow {workflow_id} optimized."
        }

    def generate_workflow_report(self) -> str:
        """Generate a report of all workflows and their statuses."""
        report = "# Workflow Automation Report\n"
        report += f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        report += "## Workflow Overview\n"
        status = self.monitor_workflow_status()
        report += f"- Total Workflows: {status['total_workflows']}\n"
        report += f"- Active Workflows: {status['active_workflows']}\n"
        report += f"- Pending Workflows: {status['pending_workflows']}\n"
        report += f"- Average Completion Time: {status['avg_completion_time']}\n"
        report += f"- Average Error Rate: {status['avg_error_rate']}\n\n"

        report += "## Workflow Details\n"
        for workflow in status["workflows"]:
            report += f"\n### {workflow['workflow_name']} ({workflow['workflow_id']})\n"
            report += f"- Status: {workflow['status']}\n"
            report += f"- Steps: {workflow['steps']}\n"
            report += f"- Completion Time: {workflow['completion_time']}\n"
            report += f"- Error Rate: {workflow['error_rate']}\n"

        return report

# ======================
# 4. TECHNICAL SUPPORT MANAGER
# ======================
class TechnicalSupportManager:
    def __init__(self, support_tickets_path: str = "data/support_tickets.csv"):
        self.support_tickets_path = support_tickets_path
        self.support_tickets = self._load_support_tickets()

    def _load_support_tickets(self) -> pd.DataFrame:
        """Load or create sample support tickets data."""
        if not os.path.exists(self.support_tickets_path):
            sample_data = {
                "ticket_id": ["TKT001", "TKT002", "TKT003"],
                "client_id": ["CL001", "CL002", "CL003"],
                "issue_type": ["System Down", "Data Error", "Login Issue"],
                "priority": ["High", "Medium", "Low"],
                "status": ["Open", "In Progress", "Resolved"],
                "assigned_to": ["admin1@bank.com", "admin2@bank.com", "admin3@bank.com"],
                "created_at": ["2024-09-15 09:00", "2024-09-15 10:00", "2024-09-15 11:00"],
                "resolved_at": [None, None, "2024-09-15 11:30"]
            }
            pd.DataFrame(sample_data).to_csv(self.support_tickets_path, index=False)
        return pd.read_csv(self.support_tickets_path)

    def create_support_ticket(self, client_id: str, issue_type: str, priority: str, assigned_to: str) -> Dict:
        """Create a new support ticket."""
        new_ticket = pd.DataFrame([{
            "ticket_id": f"TKT{len(self.support_tickets) + 1:03d}",
            "client_id": client_id,
            "issue_type": issue_type,
            "priority": priority,
            "status": "Open",
            "assigned_to": assigned_to,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "resolved_at": None
        }])
        self.support_tickets = pd.concat([self.support_tickets, new_ticket], ignore_index=True)
        self.support_tickets.to_csv(self.support_tickets_path, index=False)

        return {
            "status": "Success",
            "ticket_id": new_ticket["ticket_id"].iloc[0],
            "client_id": client_id,
            "issue_type": issue_type,
            "priority": priority,
            "assigned_to": assigned_to,
            "created_at": new_ticket["created_at"].iloc[0]
        }

    def resolve_support_ticket(self, ticket_id: str) -> Dict:
        """Resolve a support ticket."""
        ticket = self.support_tickets[self.support_tickets["ticket_id"] == ticket_id]
        if ticket.empty:
            return {"error": f"Ticket {ticket_id} not found."}

        self.support_tickets.loc[self.support_tickets["ticket_id"] == ticket_id, ["status", "resolved_at"]] = \
            ["Resolved", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        self.support_tickets.to_csv(self.support_tickets_path, index=False)

        return {
            "status": "Success",
            "ticket_id": ticket_id,
            "resolved_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "message": f"Ticket {ticket_id} resolved."
        }

    def monitor_support_metrics(self) -> Dict:
        """Monitor support ticket metrics."""
        open_tickets = len(self.support_tickets[self.support_tickets["status"] == "Open"])
        in_progress_tickets = len(self.support_tickets[self.support_tickets["status"] == "In Progress"])
        resolved_tickets = len(self.support_tickets[self.support_tickets["status"] == "Resolved"])

        avg_resolution_time = None
        resolved_tickets_data = self.support_tickets[self.support_tickets["status"] == "Resolved"]
        if not resolved_tickets_data.empty:
            resolved_tickets_data["resolution_time_minutes"] = (
                (pd.to_datetime(resolved_tickets_data["resolved_at"]) - pd.to_datetime(resolved_tickets_data["created_at"]))
                .dt.total_seconds() / 60
            )
            avg_resolution_time = resolved_tickets_data["resolution_time_minutes"].mean()

        return {
            "total_tickets": len(self.support_tickets),
            "open_tickets": open_tickets,
            "in_progress_tickets": in_progress_tickets,
            "resolved_tickets": resolved_tickets,
            "avg_resolution_time_minutes": f"{avg_resolution_time:.2f}" if avg_resolution_time else "N/A"
        }

    def generate_support_report(self) -> str:
        """Generate a report of support ticket metrics."""
        report = "# Technical Support Report\n"
        report += f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        report += "## Support Metrics Overview\n"
        metrics = self.monitor_support_metrics()
        report += f"- Total Tickets: {metrics['total_tickets']}\n"
        report += f"- Open Tickets: {metrics['open_tickets']}\n"
        report += f"- In Progress Tickets: {metrics['in_progress_tickets']}\n"
        report += f"- Resolved Tickets: {metrics['resolved_tickets']}\n"
        report += f"- Average Resolution Time: {metrics['avg_resolution_time_minutes']} mins\n\n"

        report += "## Recent Tickets\n"
        for _, ticket in self.support_tickets.tail(5).iterrows():
            report += f"\n### {ticket['issue_type']} ({ticket['ticket_id']})\n"
            report += f"- Client: {ticket['client_id']}\n"
            report += f"- Priority: {ticket['priority']}\n"
            report += f"- Status: {ticket['status']}\n"
            report += f"- Assigned To: {ticket['assigned_to']}\n"
            report += f"- Created At: {ticket['created_at']}\n"
            if not pd.isna(ticket["resolved_at"]):
                report += f"- Resolved At: {ticket['resolved_at']}\n"

        return report

# ======================
# MAIN EXECUTION
# ======================
def main():
    print("💻 **System Administration and Data Capture Toolkit**\n")
    print("Automate System Administration, Data Integrity, and Workflow Operations\n")
    print("=" * 70)

    print("\nSelect a module to run:")
    print("1. 🖥️  System Administration Manager")
    print("2. 🔒 Data Integrity Manager")
    print("3. 🔄 Workflow Automation Manager")
    print("4. 🛠️  Technical Support Manager")
    print("5. 🏃 Run All Modules (Demo)\n")

    choice = input("Enter your choice (1-5): ")

    if choice == "1":
        # System Administration Manager Demo
        print("\n🖥️  **SYSTEM ADMINISTRATION MANAGER**\n")
        admin = SystemAdministrationManager()
        health = admin.check_system_health()
        print("📊 System Health Status:")
        print(json.dumps(health, indent=2))

        report = admin.generate_system_report()
        print("\n📄 System Report:")
        print(report)

    elif choice == "2":
        # Data Integrity Manager Demo
        print("\n🔒 **DATA INTEGRITY MANAGER**\n")
        integrity = DataIntegrityManager()
        log = integrity.log_data_operation("Core Banking", "Insert", "SampleData1")
        print("📝 Data Operation Logged:")
        print(json.dumps(log, indent=2))

        verification = integrity.verify_data_integrity("LOG001", "SampleData1")
        print("\n✅ Data Integrity Verification:")
        print(json.dumps(verification, indent=2))

        report = integrity.generate_integrity_report()
        print("\n📄 Data Integrity Report:")
        print(report)

    elif choice == "3":
        # Workflow Automation Manager Demo
        print("\n🔄 **WORKFLOW AUTOMATION MANAGER**\n")
        workflow = WorkflowAutomationManager()
        status = workflow.monitor_workflow_status()
        print("📊 Workflow Status:")
        print(json.dumps(status, indent=2))

        bottlenecks = workflow.identify_workflow_bottlenecks()
        print("\n⚠️  Workflow Bottlenecks:")
        for bottleneck in bottlenecks:
            print(f"   - {bottleneck['workflow_name']} ({bottleneck['workflow_id']}): {bottleneck['issue']}")

        report = workflow.generate_workflow_report()
        print("\n📄 Workflow Report:")
        print(report)

    elif choice == "4":
        # Technical Support Manager Demo
        print("\n🛠️  **TECHNICAL SUPPORT MANAGER**\n")
        support = TechnicalSupportManager()
        ticket = support.create_support_ticket("CL001", "System Down", "High", "admin1@bank.com")
        print("🎫 Support Ticket Created:")
        print(json.dumps(ticket, indent=2))

        metrics = support.monitor_support_metrics()
        print("\n📊 Support Metrics:")
        print(json.dumps(metrics, indent=2))

        report = support.generate_support_report()
        print("\n📄 Support Report:")
        print(report)

    elif choice == "5":
        # Run All Modules
        print("\n🏃 **RUNNING ALL MODULES (DEMO)**\n")
        print("=" * 70)

        # System Administration
        print("\n🖥️  **SYSTEM ADMINISTRATION**")
        admin = SystemAdministrationManager()
        health = admin.check_system_health()
        print(f"Total Systems: {health['total_systems']}")
        print(f"Active Systems: {health['active_systems']}")
        print(f"Average Uptime: {health['avg_uptime']}")

        # Data Integrity
        print("\n🔒 **DATA INTEGRITY**")
        integrity = DataIntegrityManager()
        log = integrity.log_data_operation("Loan Management", "Update", "SampleData2")
        print(f"Data Operation Logged: {log['log_id']}")

        # Workflow Automation
        print("\n🔄 **WORKFLOW AUTOMATION**")
        workflow = WorkflowAutomationManager()
        status = workflow.monitor_workflow_status()
        print(f"Total Workflows: {status['total_workflows']}")
        print(f"Active Workflows: {status['active_workflows']}")

        # Technical Support
        print("\n🛠️  **TECHNICAL SUPPORT**")
        support = TechnicalSupportManager()
        metrics = support.monitor_support_metrics()
        print(f"Total Tickets: {metrics['total_tickets']}")
        print(f"Open Tickets: {metrics['open_tickets']}")

        print("\n" + "=" * 70)
        print("✅ All modules executed successfully!")

    else:
        print("❌ Invalid choice. Please select 1-5.")

if __name__ == "__main__":
    # Create data directory if it doesn't exist
    if not os.path.exists("data"):
        os.makedirs("data")
    main()
