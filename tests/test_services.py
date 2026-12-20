"""
Unit-тесты бизнес-логики сравнения оборудования со стандартом.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from models import EquipmentStandard, ComputerInventory
from services import compare_with_standard, get_report_as_text, _severity


def make_standard(**kwargs):
    defaults = dict(
        id=1,
        name="Test Standard",
        description="",
        min_cpu_cores=4,
        min_cpu_freq_ghz=2.5,
        min_ram_gb=8,
        min_storage_gb=256,
        storage_type="SSD",
        min_os_version="Windows 10",
        recommended_cpu_cores=8,
        recommended_ram_gb=16,
        recommended_storage_gb=512,
        is_active=True,
    )
    defaults.update(kwargs)
    s = EquipmentStandard(**defaults)
    return s


def make_inventory(**kwargs):
    defaults = dict(
        id=1,
        inventory_number="INV-001",
        employee_name="Test User",
        department="IT",
        cpu_model="Test CPU",
        cpu_cores=4,
        cpu_freq_ghz=2.5,
        ram_gb=8,
        storage_gb=256,
        storage_type="SSD",
        os_name="Windows 10",
        os_version="22H2",
    )
    defaults.update(kwargs)
    return ComputerInventory(**defaults)


def test_severity_ok():
    assert _severity(8, 4) == "ok"


def test_severity_levels():
    assert _severity(3, 4) == "low"
    assert _severity(2, 4) == "medium"
    assert _severity(1, 4) == "high"


def test_compliant_equipment():
    inv = make_inventory()
    std = make_standard()
    result = compare_with_standard(inv, std)
    assert result["is_compliant"] is True
    assert result["mismatches"] == []
    assert result["recommendations"] == []


def test_low_ram_mismatch():
    inv = make_inventory(ram_gb=4)
    std = make_standard(min_ram_gb=8)
    result = compare_with_standard(inv, std)
    assert result["is_compliant"] is False
    assert any(m["parameter"] == "Оперативная память (ГБ)" for m in result["mismatches"])
    assert len(result["recommendations"]) >= 1


def test_hdd_vs_ssd():
    inv = make_inventory(storage_type="HDD")
    std = make_standard(storage_type="SSD")
    result = compare_with_standard(inv, std)
    assert result["is_compliant"] is False
    assert any(m["parameter"] == "Тип накопителя" for m in result["mismatches"])
    assert any("HDD" in r or "SSD" in r for r in result["recommendations"])


def test_multiple_mismatches():
    inv = make_inventory(cpu_cores=2, ram_gb=4, storage_gb=128, storage_type="HDD")
    std = make_standard()
    result = compare_with_standard(inv, std)
    assert result["is_compliant"] is False
    assert len(result["mismatches"]) >= 3
    assert len(result["recommendations"]) >= 2


def test_report_text_contains_key_fields():
    inv = make_inventory(ram_gb=4)
    std = make_standard()
    result = compare_with_standard(inv, std)
    text = get_report_as_text(result)
    assert "ОТЧЁТ О СООТВЕТСТВИИ" in text
    assert "INV-001" in text
    assert "НЕСООТВЕТСТВИЯ" in text or "несоответств" in text.lower()


def test_windows11_requirement():
    inv = make_inventory(os_name="Windows 10", os_version="22H2")
    std = make_standard(min_os_version="Windows 11")
    result = compare_with_standard(inv, std)
    assert result["is_compliant"] is False
    assert any(m["parameter"] == "Операционная система" for m in result["mismatches"])
