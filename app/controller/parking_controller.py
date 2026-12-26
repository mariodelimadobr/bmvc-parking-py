# -*- coding: utf-8 -*-
"""
Camada: Controller
Arquivo: parking_controller.py
Responsabilidade: Coordenar toda a lógica de interação entre a View (GUI),
Model (SQLite) e Builder (regras de tarifa, validação e configuração).
"""

from datetime import datetime
from tkinter import simpledialog
from app.builder.config_builder import ConfigBuilder
from app.builder.pricing_builder import PricingBuilder
from app.model.spot_model import SpotModel
from app.view.parking_view import ParkingView


class ParkingController:
    def __init__(self):
        self.view = ParkingView(self)
        self.refresh_all()

    def run(self) -> None:
        self.view.mainloop()

    def refresh_all(self) -> None:
        stats = SpotModel.get_summary_stats()
        all_spots = SpotModel.get_all_spots()
        logs = SpotModel.get_recent_logs(100)

        self.view.update_kpis(stats)
        self.view.render_spot_map(all_spots)
        self.apply_filters()
        self.view.render_logs_table(logs)
        self.view.set_status(
            f"Atualizado em {datetime.now().strftime('%H:%M:%S')} | "
            f"{stats['occupied']} ocupada(s) de {stats['total']} vaga(s)."
        )

    def apply_filters(self) -> None:
        spots = SpotModel.get_all_spots(
            search=self.view.search_var.get(),
            status_filter=self.view.filter_status_var.get(),
            type_filter=self.view.filter_type_var.get(),
        )
        self.view.render_spots_table(spots)

    def on_spot_selected(self, event=None) -> None:
        selection = self.view.spots_tree.selection()
        if not selection:
            return
        values = self.view.spots_tree.item(selection[0], "values")
        self.view.form_code.set(values[0])
        self.view.form_type.set(values[1])
        self.view.form_status.set(values[2])
        self.view.form_plate.set("" if values[3] == "-" else values[3])
        self.view.form_notes.set(values[5])

    # --- AÇÃO RÁPIDA AO CLICAR NO MAPA ---
    def on_map_card_click(self, spot: dict) -> None:
        code = spot["code"]
        status = spot["status"]

        if status == "MAINTENANCE":
            self.view.show_info(
                "Manutenção",
                f"A vaga {code} está em manutenção. Altere o status na aba 'Gerenciar Vagas'.",
            )
            return

        if status == "FREE":
            raw_plate = simpledialog.askstring(
                "Registrar Entrada (Check-in)",
                f"Vaga selecionada: {code} ({spot['spot_type']})\nInforme a placa do veículo:",
                parent=self.view,
            )
            if raw_plate is None:
                return
            self._perform_check_in(code, raw_plate)
        else:
            if self.view.ask_confirm(
                "Registrar Saída (Check-out)",
                f"Liberar a vaga {code} ocupada pela placa {spot['current_plate']}?",
            ):
                self._perform_check_out(code)

    # --- CRUD DE VAGAS ---
    def handle_insert_spot(self) -> None:
        code = PricingBuilder.sanitize_code(self.view.form_code.get())
        spot_type = self.view.form_type.get()
        notes = self.view.form_notes.get().strip()

        if not PricingBuilder.is_valid_code(code):
            self.view.show_error(
                "Validação", "Código inválido. Use de 2 a 8 caracteres (ex: V21, E05)."
            )
            return

        if SpotModel.get_spot_by_code(code):
            self.view.show_error(
                "Duplicidade", f"Já existe uma vaga cadastrada com o código '{code}'."
            )
            return

        if SpotModel.create_spot(code, spot_type, notes):
            self.view.show_info("Sucesso", f"Vaga {code} cadastrada com sucesso!")
            self.view.clear_form()
            self.refresh_all()
        else:
            self.view.show_error("Erro", "Não foi possível cadastrar a vaga.")

    def handle_update_spot(self) -> None:
        code = PricingBuilder.sanitize_code(self.view.form_code.get())
        spot_type = self.view.form_type.get()
        status = self.view.form_status.get()
        notes = self.view.form_notes.get().strip()

        spot = SpotModel.get_spot_by_code(code)
        if not spot:
            self.view.show_error(
                "Não encontrada", f"Selecione ou informe uma vaga existente (ex: V01)."
            )
            return

        if spot["status"] == "OCCUPIED" and status != "OCCUPIED":
            self.view.show_error(
                "Vaga Ocupada",
                f"A vaga {code} está ocupada pela placa {spot['current_plate']}. Faça o Check-out antes de alterar o status.",
            )
            return

        if SpotModel.update_spot(code, spot_type, status, notes):
            self.view.show_info("Atualizada", f"Vaga {code} atualizada com sucesso!")
            self.refresh_all()
        else:
            self.view.show_error("Erro", "Falha ao atualizar a vaga.")

    def handle_delete_spot(self) -> None:
        code = PricingBuilder.sanitize_code(self.view.form_code.get())
        spot = SpotModel.get_spot_by_code(code)

        if not spot:
            self.view.show_error(
                "Não encontrada", "Selecione uma vaga válida para excluir."
            )
            return

        if spot["status"] == "OCCUPIED":
            self.view.show_error(
                "Bloqueado",
                f"Não é possível excluir a vaga {code} pois ela está ocupada.",
            )
            return

        if self.view.ask_confirm(
            "Confirmar Exclusão", f"Deseja realmente excluir a vaga {code}?"
        ):
            if SpotModel.delete_spot(code):
                self.view.show_info("Excluída", f"Vaga {code} removida do sistema.")
                self.view.clear_form()
                self.refresh_all()
            else:
                self.view.show_error("Erro", "Não foi possível excluir a vaga.")

    # --- CHECK-IN / CHECK-OUT PELO FORMULÁRIO ---
    def handle_check_in_from_form(self) -> None:
        code = PricingBuilder.sanitize_code(self.view.form_code.get())
        raw_plate = self.view.form_plate.get()
        self._perform_check_in(code, raw_plate)

    def handle_check_out_from_form(self) -> None:
        code = PricingBuilder.sanitize_code(self.view.form_code.get())
        if not code:
            self.view.show_error(
                "Validação", "Selecione uma vaga na tabela para registrar a saída."
            )
            return
        self._perform_check_out(code)

    def _perform_check_in(self, code: str, raw_plate: str) -> None:
        spot = SpotModel.get_spot_by_code(code)
        if not spot:
            self.view.show_error("Não encontrada", f"Vaga '{code}' não encontrada.")
            return

        if spot["status"] == "OCCUPIED":
            self.view.show_error(
                "Vaga Ocupada",
                f"A vaga {code} já está ocupada pela placa {spot['current_plate']}.",
            )
            return

        if spot["status"] == "MAINTENANCE":
            self.view.show_error("Manutenção", f"A vaga {code} está em manutenção.")
            return

        plate = PricingBuilder.sanitize_plate(raw_plate)
        if not PricingBuilder.is_valid_plate(plate):
            self.view.show_error(
                "Placa Inválida", "Informe entre 5 e 8 caracteres alfanuméricos."
            )
            return

        already_parked = SpotModel.get_spot_by_plate(plate)
        if already_parked:
            self.view.show_error(
                "Placa Duplicada",
                f"A placa {plate} já está estacionada na vaga {already_parked['code']}.",
            )
            return

        if SpotModel.occupy_spot(code, plate):
            self.view.show_info(
                "Entrada Registrada", f"Vaga {code} ocupada pela placa {plate}."
            )
            self.view.clear_form()
            self.refresh_all()

    def _perform_check_out(self, code: str) -> None:
        spot = SpotModel.get_spot_by_code(code)
        if not spot or spot["status"] != "OCCUPIED":
            self.view.show_error(
                "Vaga Livre", f"Não há veículo estacionado na vaga {code}."
            )
            return

        exit_dt = datetime.now()
        duration_min, amount = PricingBuilder.calculate_fee(spot["entry_time"], exit_dt)
        formatted_duration = PricingBuilder.format_duration(duration_min)

        SpotModel.register_log(
            spot_code=spot["code"],
            plate=spot["current_plate"],
            vehicle_type=spot["spot_type"],
            entry_time=spot["entry_time"],
            exit_time=exit_dt.isoformat(timespec="seconds"),
            duration_minutes=duration_min,
            amount_charged=amount,
        )
        SpotModel.release_spot(spot["code"])

        sym = ConfigBuilder.CURRENCY_SYMBOL
        self.view.show_info(
            "Saída Concluída",
            f"Vaga {spot['code']} liberada!\n\n"
            f"Placa: {spot['current_plate']}\n"
            f"Permanência: {formatted_duration}\n"
            f"Valor Total: {sym} {amount:.2f}",
        )
        self.view.clear_form()
        self.refresh_all()
