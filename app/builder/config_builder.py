# -*- coding: utf-8 -*-
"""
Camada: Builder
Arquivo: config_builder.py
Responsabilidade: Centralizar configurações globais, paleta minimalista dark/A4,
diretórios e parâmetros do monitor de vagas (BMVC).
"""

import os


class ConfigBuilder:
    APP_TITLE = "BMVC-PARKING-PY | Gestão de Estacionamento (B+MVC)"
    APP_GEOMETRY = "1280x760"
    MIN_WIDTH = 1080
    MIN_HEIGHT = 650

    # BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    BASE_DIR = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    DATA_DIR = os.path.join(BASE_DIR, "data")
    DB_PATH = os.path.join(DATA_DIR, "bmvc_parking.db")

    DEFAULT_TOTAL_SPOTS = 20
    DEFAULT_HOURLY_RATE = 5.00
    CURRENCY_SYMBOL = "€"

    VEHICLE_TYPES = ["Carro", "Moto", "PCD / Idoso", "Elétrico"]
    SPOT_STATUSES = ["FREE", "OCCUPIED", "MAINTENANCE"]

    # Paleta Minimalista (Dark Mode externo + Cards de alto contraste)
    COLORS = {
        "bg_dark": "#0f172a",
        "bg_panel": "#1e293b",
        "bg_card": "#f8fafc",
        "border": "#334155",
        "text_light": "#f8fafc",
        "text_muted": "#94a3b8",
        "text_dark": "#0f172a",
        "primary": "#2563eb",
        "primary_hover": "#1d4ed8",
        "success": "#16a34a",
        "success_bg": "#dcfce7",
        "danger": "#dc2626",
        "danger_bg": "#fee2e2",
        "warning": "#d97706",
        "warning_bg": "#fef3c7",
    }

    @classmethod
    def ensure_environment(cls) -> None:
        os.makedirs(cls.DATA_DIR, exist_ok=True)
