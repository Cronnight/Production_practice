from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class EquipmentStandard(db.Model):
    __tablename__ = "equipment_standards"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    description = db.Column(db.Text, default="")

    min_cpu_cores = db.Column(db.Integer, nullable=False, default=4)
    min_cpu_freq_ghz = db.Column(db.Float, nullable=False, default=2.5)
    min_ram_gb = db.Column(db.Integer, nullable=False, default=8)
    min_storage_gb = db.Column(db.Integer, nullable=False, default=256)
    storage_type = db.Column(db.String(20), nullable=False, default="SSD")
    min_os_version = db.Column(db.String(50), nullable=False, default="Windows 10")

    recommended_cpu_cores = db.Column(db.Integer, default=8)
    recommended_ram_gb = db.Column(db.Integer, default=16)
    recommended_storage_gb = db.Column(db.Integer, default=512)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "min_cpu_cores": self.min_cpu_cores,
            "min_cpu_freq_ghz": self.min_cpu_freq_ghz,
            "min_ram_gb": self.min_ram_gb,
            "min_storage_gb": self.min_storage_gb,
            "storage_type": self.storage_type,
            "min_os_version": self.min_os_version,
            "recommended_cpu_cores": self.recommended_cpu_cores,
            "recommended_ram_gb": self.recommended_ram_gb,
            "recommended_storage_gb": self.recommended_storage_gb,
            "is_active": self.is_active,
        }


class SurveyRequest(db.Model):
    __tablename__ = "survey_requests"

    id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(100), default="")
    email = db.Column(db.String(150), default="")
    # Требуемые параметры (что нужно сотруднику)
    needed_cpu_cores = db.Column(db.Integer, nullable=True)
    needed_ram_gb = db.Column(db.Integer, nullable=True)
    needed_storage_gb = db.Column(db.Integer, nullable=True)
    needed_storage_type = db.Column(db.String(20), default="SSD")
    needed_os = db.Column(db.String(50), default="")
    additional_requirements = db.Column(db.Text, default="")
    priority = db.Column(db.String(20), default="medium")
    status = db.Column(db.String(30), default="new")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "employee_name": self.employee_name,
            "department": self.department,
            "position": self.position,
            "email": self.email,
            "needed_cpu_cores": self.needed_cpu_cores,
            "needed_ram_gb": self.needed_ram_gb,
            "needed_storage_gb": self.needed_storage_gb,
            "needed_storage_type": self.needed_storage_type,
            "needed_os": self.needed_os,
            "additional_requirements": self.additional_requirements,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ComputerInventory(db.Model):
    __tablename__ = "computer_inventory"

    id = db.Column(db.Integer, primary_key=True)
    inventory_number = db.Column(db.String(50), unique=True, nullable=False)
    employee_name = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), default="")

    cpu_model = db.Column(db.String(150), default="")
    cpu_cores = db.Column(db.Integer, nullable=False)
    cpu_freq_ghz = db.Column(db.Float, nullable=False)
    ram_gb = db.Column(db.Integer, nullable=False)
    storage_gb = db.Column(db.Integer, nullable=False)
    storage_type = db.Column(db.String(20), nullable=False)  # HDD / SSD / NVMe
    os_name = db.Column(db.String(80), nullable=False)
    os_version = db.Column(db.String(50), default="")
    notes = db.Column(db.Text, default="")
    last_checked = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "inventory_number": self.inventory_number,
            "employee_name": self.employee_name,
            "department": self.department,
            "cpu_model": self.cpu_model,
            "cpu_cores": self.cpu_cores,
            "cpu_freq_ghz": self.cpu_freq_ghz,
            "ram_gb": self.ram_gb,
            "storage_gb": self.storage_gb,
            "storage_type": self.storage_type,
            "os_name": self.os_name,
            "os_version": self.os_version,
            "notes": self.notes,
            "last_checked": self.last_checked.isoformat() if self.last_checked else None,
        }


class ComparisonReport(db.Model):
    __tablename__ = "comparison_reports"

    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(db.Integer, db.ForeignKey("computer_inventory.id"), nullable=False)
    standard_id = db.Column(db.Integer, db.ForeignKey("equipment_standards.id"), nullable=False)
    is_compliant = db.Column(db.Boolean, default=False)
    mismatches_json = db.Column(db.Text, default="[]")
    recommendations_json = db.Column(db.Text, default="[]")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    inventory = db.relationship("ComputerInventory", backref="reports")
    standard = db.relationship("EquipmentStandard", backref="reports")
