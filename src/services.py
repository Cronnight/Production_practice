import json
from typing import Dict, List, Any

from models import EquipmentStandard, ComputerInventory, ComparisonReport, db

REPLACEMENT_SUGGESTIONS = {
    "cpu_cores": {
        "low": "Рекомендуется процессор не ниже Intel Core i5 / AMD Ryzen 5 (6+ ядер)",
        "medium": "Рекомендуется процессор Intel Core i7 / AMD Ryzen 7 (8+ ядер)",
        "high": "Рекомендуется процессор Intel Core i9 / AMD Ryzen 9 или рабочая станция",
    },
    "ram_gb": {
        "low": "Увеличить ОЗУ до 16 ГБ (модули DDR4/DDR5)",
        "medium": "Увеличить ОЗУ до 32 ГБ",
        "high": "Увеличить ОЗУ до 64 ГБ и выше (для ресурсоёмких задач)",
    },
    "storage_gb": {
        "low": "Заменить накопитель на SSD 512 ГБ",
        "medium": "Установить NVMe SSD 1 ТБ",
        "high": "Установить NVMe SSD 2 ТБ + дополнительный HDD для архива",
    },
    "storage_type": {
        "HDD": "Критично: заменить HDD на SSD/NVMe — прирост скорости загрузки и работы в разы",
        "SSD": "Рекомендуется переход на NVMe для ещё большей скорости",
        "default": "Использовать SSD или NVMe",
    },
    "os": {
        "default": "Обновить операционную систему до актуальной поддерживаемой версии (Windows 11 / актуальный LTS Linux)",
    },
}


def _severity(current: float, minimum: float) -> str:
    if current >= minimum:
        return "ok"
    ratio = current / minimum if minimum else 0
    if ratio >= 0.7:
        return "low"
    if ratio >= 0.4:
        return "medium"
    return "high"


def compare_with_standard(
    inventory: ComputerInventory,
    standard: EquipmentStandard,
) -> Dict[str, Any]:

    mismatches: List[Dict[str, Any]] = []
    recommendations: List[str] = []

    if inventory.cpu_cores < standard.min_cpu_cores:
        sev = _severity(inventory.cpu_cores, standard.min_cpu_cores)
        mismatches.append({
            "parameter": "Количество ядер CPU",
            "current": inventory.cpu_cores,
            "required_min": standard.min_cpu_cores,
            "recommended": standard.recommended_cpu_cores,
            "severity": sev,
        })
        recommendations.append(REPLACEMENT_SUGGESTIONS["cpu_cores"].get(sev, REPLACEMENT_SUGGESTIONS["cpu_cores"]["medium"]))

    if inventory.cpu_freq_ghz < standard.min_cpu_freq_ghz:
        sev = _severity(inventory.cpu_freq_ghz, standard.min_cpu_freq_ghz)
        mismatches.append({
            "parameter": "Частота CPU (ГГц)",
            "current": inventory.cpu_freq_ghz,
            "required_min": standard.min_cpu_freq_ghz,
            "recommended": standard.min_cpu_freq_ghz + 0.5,
            "severity": sev,
        })
        recommendations.append("Рекомендуется процессор с более высокой базовой/турбо-частотой")

    if inventory.ram_gb < standard.min_ram_gb:
        sev = _severity(inventory.ram_gb, standard.min_ram_gb)
        mismatches.append({
            "parameter": "Оперативная память (ГБ)",
            "current": inventory.ram_gb,
            "required_min": standard.min_ram_gb,
            "recommended": standard.recommended_ram_gb,
            "severity": sev,
        })
        recommendations.append(REPLACEMENT_SUGGESTIONS["ram_gb"].get(sev, REPLACEMENT_SUGGESTIONS["ram_gb"]["medium"]))

    if inventory.storage_gb < standard.min_storage_gb:
        sev = _severity(inventory.storage_gb, standard.min_storage_gb)
        mismatches.append({
            "parameter": "Объём накопителя (ГБ)",
            "current": inventory.storage_gb,
            "required_min": standard.min_storage_gb,
            "recommended": standard.recommended_storage_gb,
            "severity": sev,
        })
        recommendations.append(REPLACEMENT_SUGGESTIONS["storage_gb"].get(sev, REPLACEMENT_SUGGESTIONS["storage_gb"]["medium"]))

    type_rank = {"HDD": 1, "SSD": 2, "NVMe": 3}
    current_rank = type_rank.get(inventory.storage_type.upper(), 0)
    required_rank = type_rank.get(standard.storage_type.upper(), 2)
    if current_rank < required_rank:
        mismatches.append({
            "parameter": "Тип накопителя",
            "current": inventory.storage_type,
            "required_min": standard.storage_type,
            "recommended": "NVMe",
            "severity": "high" if inventory.storage_type.upper() == "HDD" else "medium",
        })
        key = inventory.storage_type.upper() if inventory.storage_type.upper() in REPLACEMENT_SUGGESTIONS["storage_type"] else "default"
        recommendations.append(REPLACEMENT_SUGGESTIONS["storage_type"][key])

    if standard.min_os_version and standard.min_os_version.lower() not in (inventory.os_name + " " + (inventory.os_version or "")).lower():
        # Если стандарт требует Windows 11, а стоит Windows 10 — mismatch
        if "windows 11" in standard.min_os_version.lower() and "windows 10" in inventory.os_name.lower():
            mismatches.append({
                "parameter": "Операционная система",
                "current": f"{inventory.os_name} {inventory.os_version}".strip(),
                "required_min": standard.min_os_version,
                "recommended": standard.min_os_version,
                "severity": "medium",
            })
            recommendations.append(REPLACEMENT_SUGGESTIONS["os"]["default"])

    is_compliant = len(mismatches) == 0

    return {
        "is_compliant": is_compliant,
        "mismatches": mismatches,
        "recommendations": list(dict.fromkeys(recommendations)),  # unique preserve order
        "inventory": inventory.to_dict(),
        "standard": standard.to_dict(),
    }


def save_comparison_report(
    inventory: ComputerInventory,
    standard: EquipmentStandard,
    result: Dict[str, Any],
) -> ComparisonReport:
    report = ComparisonReport(
        inventory_id=inventory.id,
        standard_id=standard.id,
        is_compliant=result["is_compliant"],
        mismatches_json=json.dumps(result["mismatches"], ensure_ascii=False),
        recommendations_json=json.dumps(result["recommendations"], ensure_ascii=False),
    )
    db.session.add(report)
    db.session.commit()
    return report


def get_report_as_text(result: Dict[str, Any]) -> str:
    lines = []
    inv = result["inventory"]
    std = result["standard"]
    lines.append("=" * 60)
    lines.append("ОТЧЁТ О СООТВЕТСТВИИ ОБОРУДОВАНИЯ СТАНДАРТУ")
    lines.append("=" * 60)
    lines.append(f"Инвентарный номер: {inv.get('inventory_number')}")
    lines.append(f"Сотрудник: {inv.get('employee_name')}")
    lines.append(f"Отдел: {inv.get('department')}")
    lines.append(f"Стандарт: {std.get('name')}")
    lines.append(f"Дата проверки: {inv.get('last_checked', '—')}")
    lines.append("")
    lines.append("--- Текущее состояние ---")
    lines.append(f"CPU: {inv.get('cpu_model')} | {inv.get('cpu_cores')} ядер @ {inv.get('cpu_freq_ghz')} ГГц")
    lines.append(f"ОЗУ: {inv.get('ram_gb')} ГБ")
    lines.append(f"Накопитель: {inv.get('storage_gb')} ГБ ({inv.get('storage_type')})")
    lines.append(f"ОС: {inv.get('os_name')} {inv.get('os_version')}")
    lines.append("")
    if result["is_compliant"]:
        lines.append("РЕЗУЛЬТАТ: Оборудование СООТВЕТСТВУЕТ стандарту.")
    else:
        lines.append("РЕЗУЛЬТАТ: Обнаружены НЕСООТВЕТСТВИЯ.")
        lines.append("")
        lines.append("--- Несоответствия ---")
        for m in result["mismatches"]:
            lines.append(
                f"• {m['parameter']}: текущее={m['current']}, "
                f"минимум={m['required_min']}, рекомендуется={m.get('recommended')}, "
                f"серьёзность={m['severity']}"
            )
        lines.append("")
        lines.append("--- Рекомендации по замене ---")
        for i, rec in enumerate(result["recommendations"], 1):
            lines.append(f"{i}. {rec}")
    lines.append("=" * 60)
    return "\n".join(lines)
