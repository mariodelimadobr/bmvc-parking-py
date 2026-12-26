# -*- coding: utf-8 -*-
"""
Camada: Builder
Arquivo: database_builder.py
Responsabilidade: Gerenciar conexão SQLite, criação/migração do schema
e seed inicial das vagas.
"""

import sqlite3
from app.builder.config_builder import ConfigBuilder


class DatabaseBuilder:
    @staticmethod
    def get_connection() -> sqlite3.Connection:
        ConfigBuilder.ensure_environment()
        conn = sqlite3.connect(ConfigBuilder.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def initialize_database() -> None:
        conn = DatabaseBuilder.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS spots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                spot_type TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'FREE',
                current_plate TEXT,
                entry_time TEXT,
                notes TEXT DEFAULT ''
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                spot_code TEXT NOT NULL,
                plate TEXT NOT NULL,
                vehicle_type TEXT NOT NULL,
                entry_time TEXT NOT NULL,
                exit_time TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                amount_charged REAL NOT NULL
            )
        """)

        # Migração segura caso o usuário já tenha o banco da versão CLI sem a coluna 'notes'
        columns = [
            row["name"] for row in cursor.execute("PRAGMA table_info(spots)").fetchall()
        ]
        if "notes" not in columns:
            cursor.execute("ALTER TABLE spots ADD COLUMN notes TEXT DEFAULT ''")

        # Seed inicial se a tabela estiver vazia
        total = cursor.execute("SELECT COUNT(*) as total FROM spots").fetchone()[
            "total"
        ]
        if total == 0:
            spots_seed = []
            for i in range(1, ConfigBuilder.DEFAULT_TOTAL_SPOTS + 1):
                code = f"V{i:02d}"
                if i <= 12:
                    s_type = "Carro"
                elif i <= 16:
                    s_type = "Moto"
                elif i <= 18:
                    s_type = "PCD / Idoso"
                else:
                    s_type = "Elétrico"
                spots_seed.append((code, s_type, "FREE", None, None, ""))

            cursor.executemany(
                """
                INSERT INTO spots (code, spot_type, status, current_plate, entry_time, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                spots_seed,
            )

        conn.commit()
        conn.close()
