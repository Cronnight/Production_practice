import os
from pathlib import Path

from flask import Flask
from models import db, EquipmentStandard
from routes import bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-practice-secret-key-change-me")

   
    base_dir = Path(__file__).resolve().parent.parent
    db_dir = base_dir / "instance"
    db_dir.mkdir(parents=True, exist_ok=True)
    db_path = (db_dir / "equipment_practice.db").as_posix()

    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", f"sqlite:///{db_path}")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
        _seed_defaults()

    return app


def _seed_defaults():
    if EquipmentStandard.query.count() == 0:
        defaults = [
            EquipmentStandard(
                name="Базовый офисный",
                description="Стандарт для обычных офисных сотрудников (документы, почта, браузер).",
                min_cpu_cores=4,
                min_cpu_freq_ghz=2.4,
                min_ram_gb=8,
                min_storage_gb=256,
                storage_type="SSD",
                min_os_version="Windows 10",
                recommended_cpu_cores=6,
                recommended_ram_gb=16,
                recommended_storage_gb=512,
            ),
            EquipmentStandard(
                name="Разработчик / Аналитик",
                description="Для разработчиков, аналитиков данных, работы с IDE и виртуальными машинами.",
                min_cpu_cores=8,
                min_cpu_freq_ghz=3.0,
                min_ram_gb=16,
                min_storage_gb=512,
                storage_type="NVMe",
                min_os_version="Windows 11",
                recommended_cpu_cores=12,
                recommended_ram_gb=32,
                recommended_storage_gb=1024,
            ),
            EquipmentStandard(
                name="Минимальный (legacy)",
                description="Допустимый минимум для лёгких задач до плановой модернизации.",
                min_cpu_cores=2,
                min_cpu_freq_ghz=2.0,
                min_ram_gb=4,
                min_storage_gb=128,
                storage_type="SSD",
                min_os_version="Windows 10",
                recommended_cpu_cores=4,
                recommended_ram_gb=8,
                recommended_storage_gb=256,
            ),
        ]
        for s in defaults:
            db.session.add(s)
        db.session.commit()


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, host="127.0.0.1", port=5000)