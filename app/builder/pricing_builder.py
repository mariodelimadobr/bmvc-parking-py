# -*- coding: utf-8 -*-
"""
Camada: Builder
Arquivo: pricing_builder.py
Responsabilidade: Sanitização/validação de placas, códigos de vaga e cálculo tarifário.
"""

import math
import re
from datetime import datetime
from app.builder.config_builder import ConfigBuilder


class PricingBuilder:
    @staticmethod
    def sanitize_plate(plate: str) -> str:
        return re.sub(r"[^A-Z0-9]", "", (plate or "").strip().upper())

    @staticmethod
    def is_valid_plate(plate: str) -> bool:
        cleaned = PricingBuilder.sanitize_plate(plate)
        return 5 <= len(cleaned) <= 8

    @staticmethod
    def sanitize_code(code: str) -> str:
        return re.sub(r"[^A-Z0-9_-]", "", (code or "").strip().upper())

    @staticmethod
    def is_valid_code(code: str) -> bool:
        cleaned = PricingBuilder.sanitize_code(code)
        return 2 <= len(cleaned) <= 8

    @staticmethod
    def calculate_fee(
        entry_time_iso: str, exit_time_dt: datetime = None
    ) -> tuple[int, float]:
        if exit_time_dt is None:
            exit_time_dt = datetime.now()

        entry_dt = datetime.fromisoformat(entry_time_iso)
        delta_seconds = max(0, (exit_time_dt - entry_dt).total_seconds())
        duration_minutes = max(1, int(delta_seconds // 60))
        hours_billed = max(1, math.ceil(duration_minutes / 60))
        amount = round(hours_billed * ConfigBuilder.DEFAULT_HOURLY_RATE, 2)
        return duration_minutes, amount

    @staticmethod
    def format_duration(minutes: int) -> str:
        hours, mins = divmod(minutes, 60)
        return f"{hours:02d}h {mins:02d}m"
