# -*- coding: utf-8 -*-
"""
Camada: Model
Arquivo: spot_model.py
Responsabilidade: Operações CRUD completas (Insert, Select, Update, Delete),
Check-in, Check-out, estatísticas do dashboard e histórico de movimentações.
"""

from datetime import datetime
from typing import Optional
from app.builder.database_builder import DatabaseBuilder


class SpotModel:
    @staticmethod
    def get_all_spots(
        search: str = "", status_filter: str = "TODOS", type_filter: str = "TODOS"
    ) -> list[dict]:
        conn = DatabaseBuilder.get_connection()
        query = "SELECT * FROM spots WHERE 1=1"
        params = []

        if search:
            like = f"%{search.strip()}%"
            query += " AND (UPPER(code) LIKE UPPER(?) OR UPPER(COALESCE(current_plate, '')) LIKE UPPER(?) OR UPPER(COALESCE(notes, '')) LIKE UPPER(?))"
            params.extend([like, like, like])

        if status_filter != "TODOS":
            query += " AND status = ?"
            params.append(status_filter)

        if type_filter != "TODOS":
            query += " AND spot_type = ?"
            params.append(type_filter)

        query += " ORDER BY code ASC"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_spot_by_code(code: str) -> Optional[dict]:
        conn = DatabaseBuilder.get_connection()
        row = conn.execute(
            "SELECT * FROM spots WHERE UPPER(code) = UPPER(?)", (code.strip(),)
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_spot_by_plate(plate: str) -> Optional[dict]:
        conn = DatabaseBuilder.get_connection()
        row = conn.execute(
            "SELECT * FROM spots WHERE UPPER(current_plate) = UPPER(?) AND status = 'OCCUPIED'",
            (plate.strip(),),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    # --- CRUD DE VAGAS (INSERT, UPDATE, DELETE) ---
    @staticmethod
    def create_spot(code: str, spot_type: str, notes: str = "") -> bool:
        conn = DatabaseBuilder.get_connection()
        try:
            conn.execute(
                """
                INSERT INTO spots (code, spot_type, status, current_plate, entry_time, notes)
                VALUES (?, ?, 'FREE', NULL, NULL, ?)
                """,
                (code.strip().upper(), spot_type, notes.strip()),
            )
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    @staticmethod
    def update_spot(code: str, spot_type: str, status: str, notes: str = "") -> bool:
        conn = DatabaseBuilder.get_connection()
        if status == "OCCUPIED":
            cursor = conn.execute(
                """
                UPDATE spots
                SET spot_type = ?, notes = ?
                WHERE UPPER(code) = UPPER(?)
                """,
                (spot_type, notes.strip(), code.strip()),
            )
        else:
            cursor = conn.execute(
                """
                UPDATE spots
                SET spot_type = ?, status = ?, current_plate = NULL, entry_time = NULL, notes = ?
                WHERE UPPER(code) = UPPER(?)
                """,
                (spot_type, status, notes.strip(), code.strip()),
            )
        conn.commit()
        updated = cursor.rowcount > 0
        conn.close()
        return updated

    @staticmethod
    def delete_spot(code: str) -> bool:
        conn = DatabaseBuilder.get_connection()
        cursor = conn.execute(
            "DELETE FROM spots WHERE UPPER(code) = UPPER(?) AND status != 'OCCUPIED'",
            (code.strip(),),
        )
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    # --- OPERAÇÕES DE ESTACIONAMENTO (CHECK-IN / CHECK-OUT) ---
    @staticmethod
    def occupy_spot(code: str, plate: str) -> bool:
        now_iso = datetime.now().isoformat(timespec="seconds")
        conn = DatabaseBuilder.get_connection()
        cursor = conn.execute(
            """
            UPDATE spots
            SET status = 'OCCUPIED', current_plate = ?, entry_time = ?
            WHERE UPPER(code) = UPPER(?) AND status = 'FREE'
            """,
            (plate, now_iso, code.strip()),
        )
        conn.commit()
        updated = cursor.rowcount > 0
        conn.close()
        return updated

    @staticmethod
    def release_spot(code: str) -> bool:
        conn = DatabaseBuilder.get_connection()
        cursor = conn.execute(
            """
            UPDATE spots
            SET status = 'FREE', current_plate = NULL, entry_time = NULL
            WHERE UPPER(code) = UPPER(?) AND status = 'OCCUPIED'
            """,
            (code.strip(),),
        )
        conn.commit()
        updated = cursor.rowcount > 0
        conn.close()
        return updated

    @staticmethod
    def register_log(
        spot_code: str,
        plate: str,
        vehicle_type: str,
        entry_time: str,
        exit_time: str,
        duration_minutes: int,
        amount_charged: float,
    ) -> None:
        conn = DatabaseBuilder.get_connection()
        conn.execute(
            """
            INSERT INTO logs (spot_code, plate, vehicle_type, entry_time, exit_time, duration_minutes, amount_charged)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                spot_code,
                plate,
                vehicle_type,
                entry_time,
                exit_time,
                duration_minutes,
                amount_charged,
            ),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def get_summary_stats() -> dict:
        conn = DatabaseBuilder.get_connection()
        total = conn.execute("SELECT COUNT(*) as c FROM spots").fetchone()["c"]
        occupied = conn.execute(
            "SELECT COUNT(*) as c FROM spots WHERE status = 'OCCUPIED'"
        ).fetchone()["c"]
        maintenance = conn.execute(
            "SELECT COUNT(*) as c FROM spots WHERE status = 'MAINTENANCE'"
        ).fetchone()["c"]
        free = total - occupied - maintenance
        revenue_row = conn.execute(
            "SELECT COALESCE(SUM(amount_charged), 0) as total_rev FROM logs"
        ).fetchone()
        trips_row = conn.execute("SELECT COUNT(*) as total_trips FROM logs").fetchone()
        conn.close()

        active_total = max(1, total - maintenance)
        return {
            "total": total,
            "free": free,
            "occupied": occupied,
            "maintenance": maintenance,
            "occupancy_rate": (
                round((occupied / active_total * 100), 1) if total > 0 else 0.0
            ),
            "total_revenue": round(float(revenue_row["total_rev"]), 2),
            "total_trips": int(trips_row["total_trips"]),
        }

    @staticmethod
    def get_recent_logs(limit: int = 50) -> list[dict]:
        conn = DatabaseBuilder.get_connection()
        rows = conn.execute(
            "SELECT * FROM logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
