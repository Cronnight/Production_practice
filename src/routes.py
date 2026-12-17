import csv
import io
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response, jsonify
from models import db, EquipmentStandard, SurveyRequest, ComputerInventory, ComparisonReport
from services import compare_with_standard, save_comparison_report, get_report_as_text

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    stats = {
        "surveys": SurveyRequest.query.count(),
        "inventory": ComputerInventory.query.count(),
        "standards": EquipmentStandard.query.filter_by(is_active=True).count(),
        "reports": ComparisonReport.query.count(),
    }
    recent_surveys = SurveyRequest.query.order_by(SurveyRequest.created_at.desc()).limit(5).all()
    return render_template("index.html", stats=stats, recent_surveys=recent_surveys)

@bp.route("/survey", methods=["GET", "POST"])
def survey():
    if request.method == "POST":
        try:
            item = SurveyRequest(
                employee_name=request.form["employee_name"].strip(),
                department=request.form["department"].strip(),
                position=request.form.get("position", "").strip(),
                email=request.form.get("email", "").strip(),
                needed_cpu_cores=int(request.form["needed_cpu_cores"]) if request.form.get("needed_cpu_cores") else None,
                needed_ram_gb=int(request.form["needed_ram_gb"]) if request.form.get("needed_ram_gb") else None,
                needed_storage_gb=int(request.form["needed_storage_gb"]) if request.form.get("needed_storage_gb") else None,
                needed_storage_type=request.form.get("needed_storage_type", "SSD"),
                needed_os=request.form.get("needed_os", "").strip(),
                additional_requirements=request.form.get("additional_requirements", "").strip(),
                priority=request.form.get("priority", "medium"),
            )
            if not item.employee_name or not item.department:
                flash("ФИО и отдел обязательны.", "danger")
                return redirect(url_for("main.survey"))
            db.session.add(item)
            db.session.commit()
            flash("Заявка успешно создана и сохранена.", "success")
            return redirect(url_for("main.survey_list"))
        except (ValueError, KeyError) as e:
            flash(f"Ошибка заполнения формы: {e}", "danger")
            return redirect(url_for("main.survey"))
    return render_template("survey_form.html")


@bp.route("/surveys")
def survey_list():
    status = request.args.get("status")
    q = SurveyRequest.query
    if status:
        q = q.filter_by(status=status)
    items = q.order_by(SurveyRequest.created_at.desc()).all()
    return render_template("survey_list.html", items=items, current_status=status)


@bp.route("/surveys/<int:item_id>/status", methods=["POST"])
def survey_status(item_id):
    item = SurveyRequest.query.get_or_404(item_id)
    new_status = request.form.get("status")
    if new_status in ("new", "in_progress", "closed"):
        item.status = new_status
        db.session.commit()
        flash("Статус обновлён.", "success")
    return redirect(url_for("main.survey_list"))

@bp.route("/standards")
def standards_list():
    items = EquipmentStandard.query.order_by(EquipmentStandard.name).all()
    return render_template("standards_list.html", items=items)


@bp.route("/standards/new", methods=["GET", "POST"])
def standard_new():
    if request.method == "POST":
        try:
            item = EquipmentStandard(
                name=request.form["name"].strip(),
                description=request.form.get("description", "").strip(),
                min_cpu_cores=int(request.form["min_cpu_cores"]),
                min_cpu_freq_ghz=float(request.form["min_cpu_freq_ghz"]),
                min_ram_gb=int(request.form["min_ram_gb"]),
                min_storage_gb=int(request.form["min_storage_gb"]),
                storage_type=request.form.get("storage_type", "SSD"),
                min_os_version=request.form.get("min_os_version", "Windows 10"),
                recommended_cpu_cores=int(request.form.get("recommended_cpu_cores") or 8),
                recommended_ram_gb=int(request.form.get("recommended_ram_gb") or 16),
                recommended_storage_gb=int(request.form.get("recommended_storage_gb") or 512),
            )
            db.session.add(item)
            db.session.commit()
            flash("Стандарт создан.", "success")
            return redirect(url_for("main.standards_list"))
        except Exception as e:
            flash(f"Ошибка: {e}", "danger")
    return render_template("standard_form.html", item=None)


@bp.route("/standards/<int:item_id>/edit", methods=["GET", "POST"])
def standard_edit(item_id):
    item = EquipmentStandard.query.get_or_404(item_id)
    if request.method == "POST":
        try:
            item.name = request.form["name"].strip()
            item.description = request.form.get("description", "").strip()
            item.min_cpu_cores = int(request.form["min_cpu_cores"])
            item.min_cpu_freq_ghz = float(request.form["min_cpu_freq_ghz"])
            item.min_ram_gb = int(request.form["min_ram_gb"])
            item.min_storage_gb = int(request.form["min_storage_gb"])
            item.storage_type = request.form.get("storage_type", "SSD")
            item.min_os_version = request.form.get("min_os_version", "Windows 10")
            item.recommended_cpu_cores = int(request.form.get("recommended_cpu_cores") or 8)
            item.recommended_ram_gb = int(request.form.get("recommended_ram_gb") or 16)
            item.recommended_storage_gb = int(request.form.get("recommended_storage_gb") or 512)
            item.is_active = request.form.get("is_active") == "on"
            db.session.commit()
            flash("Стандарт обновлён.", "success")
            return redirect(url_for("main.standards_list"))
        except Exception as e:
            flash(f"Ошибка: {e}", "danger")
    return render_template("standard_form.html", item=item)

@bp.route("/inventory")
def inventory_list():
    items = ComputerInventory.query.order_by(ComputerInventory.employee_name).all()
    return render_template("inventory_list.html", items=items)


@bp.route("/inventory/new", methods=["GET", "POST"])
def inventory_new():
    if request.method == "POST":
        try:
            item = ComputerInventory(
                inventory_number=request.form["inventory_number"].strip(),
                employee_name=request.form["employee_name"].strip(),
                department=request.form.get("department", "").strip(),
                cpu_model=request.form.get("cpu_model", "").strip(),
                cpu_cores=int(request.form["cpu_cores"]),
                cpu_freq_ghz=float(request.form["cpu_freq_ghz"]),
                ram_gb=int(request.form["ram_gb"]),
                storage_gb=int(request.form["storage_gb"]),
                storage_type=request.form.get("storage_type", "SSD"),
                os_name=request.form.get("os_name", "Windows").strip(),
                os_version=request.form.get("os_version", "").strip(),
                notes=request.form.get("notes", "").strip(),
            )
            db.session.add(item)
            db.session.commit()
            flash("Запись об оборудовании добавлена.", "success")
            return redirect(url_for("main.inventory_list"))
        except Exception as e:
            flash(f"Ошибка: {e}", "danger")
    return render_template("inventory_form.html", item=None)

@bp.route("/compare", methods=["GET", "POST"])
def compare():
    inventories = ComputerInventory.query.all()
    standards = EquipmentStandard.query.filter_by(is_active=True).all()
    result = None
    report_text = None

    if request.method == "POST":
        inv_id = int(request.form["inventory_id"])
        std_id = int(request.form["standard_id"])
        inv = ComputerInventory.query.get_or_404(inv_id)
        std = EquipmentStandard.query.get_or_404(std_id)
        result = compare_with_standard(inv, std)
        save_comparison_report(inv, std, result)
        report_text = get_report_as_text(result)
        flash("Сравнение выполнено и сохранено.", "success")

    return render_template(
        "compare.html",
        inventories=inventories,
        standards=standards,
        result=result,
        report_text=report_text,
    )


@bp.route("/reports")
def reports_list():
    items = ComparisonReport.query.order_by(ComparisonReport.created_at.desc()).all()
    return render_template("reports_list.html", items=items)


@bp.route("/reports/<int:report_id>/export")
def report_export(report_id):
    report = ComparisonReport.query.get_or_404(report_id)
    inv = report.inventory
    std = report.standard
    mismatches = json.loads(report.mismatches_json or "[]")
    recommendations = json.loads(report.recommendations_json or "[]")

    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["Параметр", "Значение"])
    writer.writerow(["Инвентарный номер", inv.inventory_number])
    writer.writerow(["Сотрудник", inv.employee_name])
    writer.writerow(["Отдел", inv.department])
    writer.writerow(["Стандарт", std.name])
    writer.writerow(["Соответствует", "Да" if report.is_compliant else "Нет"])
    writer.writerow([])
    writer.writerow(["Параметр несоответствия", "Текущее", "Минимум", "Рекомендуется", "Серьёзность"])
    for m in mismatches:
        writer.writerow([
            m.get("parameter"),
            m.get("current"),
            m.get("required_min"),
            m.get("recommended"),
            m.get("severity"),
        ])
    writer.writerow([])
    writer.writerow(["Рекомендации"])
    for r in recommendations:
        writer.writerow([r])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=report_{report_id}.csv"},
    )


@bp.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "equipment-compliance"})
