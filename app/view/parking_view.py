# -*- coding: utf-8 -*-
"""
Camada: View
Arquivo: parking_view.py
Responsabilidade: Construir a interface gráfica Desktop (Tkinter) com
Dashboard de KPIs, Mapa Visual de Vagas, Tabela CRUD (Insert/Update/Delete)
e Histórico de Movimentações. Zero regras de negócio ou SQL nesta camada.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from app.builder.config_builder import ConfigBuilder


class ParkingView(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.colors = ConfigBuilder.COLORS

        self.title(ConfigBuilder.APP_TITLE)
        self.geometry(ConfigBuilder.APP_GEOMETRY)
        self.minsize(ConfigBuilder.MIN_WIDTH, ConfigBuilder.MIN_HEIGHT)
        self.configure(bg=self.colors["bg_dark"])

        self._setup_styles()
        self._build_header()
        self._build_kpi_bar()
        self._build_tabs()
        self._build_status_bar()

    def _setup_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TNotebook", background=self.colors["bg_dark"], borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=self.colors["bg_panel"],
            foreground=self.colors["text_light"],
            padding=[16, 8],
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.colors["primary"])],
            foreground=[("selected", "#ffffff")],
        )

        style.configure(
            "Treeview",
            background="#ffffff",
            foreground=self.colors["text_dark"],
            rowheight=28,
            fieldbackground="#ffffff",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background=self.colors["bg_panel"],
            foreground=self.colors["text_light"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", self.colors["primary"])],
            foreground=[("selected", "#fff")],
        )

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=self.colors["bg_panel"], height=56, padx=18)
        header.pack(fill="x", side="top")

        tk.Label(
            header,
            text="BMVC-PARKING-PY",
            bg=self.colors["bg_panel"],
            fg=self.colors["text_light"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left", pady=12)

        tk.Label(
            header,
            text="Monitor & Gestão de Vagas  •  Arquitetura B+MVC",
            bg=self.colors["bg_panel"],
            fg=self.colors["text_muted"],
            font=("Segoe UI", 10),
        ).pack(side="left", padx=12, pady=15)

        btn_refresh = tk.Button(
            header,
            text="⟳ Atualizar Dados",
            bg=self.colors["primary"],
            fg="#ffffff",
            activebackground=self.colors["primary_hover"],
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.controller.refresh_all,
        )
        btn_refresh.pack(side="right", pady=11)

    def _build_kpi_bar(self) -> None:
        kpi_frame = tk.Frame(self, bg=self.colors["bg_dark"], padx=14, pady=12)
        kpi_frame.pack(fill="x")

        self.kpi_vars = {
            "total": tk.StringVar(value="0"),
            "free": tk.StringVar(value="0"),
            "occupied": tk.StringVar(value="0"),
            "maintenance": tk.StringVar(value="0"),
            "occupancy_rate": tk.StringVar(value="0.0%"),
            "total_revenue": tk.StringVar(
                value=f"{ConfigBuilder.CURRENCY_SYMBOL} 0.00"
            ),
        }

        cards = [
            ("TOTAL DE VAGAS", "total", self.colors["primary"]),
            ("LIVRES", "free", self.colors["success"]),
            ("OCUPADAS", "occupied", self.colors["danger"]),
            ("MANUTENÇÃO", "maintenance", self.colors["warning"]),
            ("TAXA DE OCUPAÇÃO", "occupancy_rate", "#0284c7"),
            ("RECEITA ACUMULADA", "total_revenue", "#7c3aed"),
        ]

        for idx, (label, key, accent) in enumerate(cards):
            kpi_frame.columnconfigure(idx, weight=1)
            card = tk.Frame(
                kpi_frame,
                bg=self.colors["bg_panel"],
                highlightthickness=1,
                highlightbackground=self.colors["border"],
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=5)

            bar = tk.Frame(card, bg=accent, height=4)
            bar.pack(fill="x", side="top")

            tk.Label(
                card,
                text=label,
                bg=self.colors["bg_panel"],
                fg=self.colors["text_muted"],
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w", padx=12, pady=(8, 0))

            tk.Label(
                card,
                textvariable=self.kpi_vars[key],
                bg=self.colors["bg_panel"],
                fg=self.colors["text_light"],
                font=("Segoe UI", 17, "bold"),
            ).pack(anchor="w", padx=12, pady=(2, 10))

    def _build_tabs(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=(0, 10))

        self.tab_dashboard = tk.Frame(self.notebook, bg=self.colors["bg_card"])
        self.tab_manage = tk.Frame(self.notebook, bg=self.colors["bg_card"])
        self.tab_logs = tk.Frame(self.notebook, bg=self.colors["bg_card"])

        self.notebook.add(self.tab_dashboard, text="  Dashboard & Mapa de Vagas  ")
        self.notebook.add(self.tab_manage, text="  Gerenciar Vagas (CRUD)  ")
        self.notebook.add(self.tab_logs, text="  Histórico de Movimentações  ")

        self._build_dashboard_tab()
        self._build_manage_tab()
        self._build_logs_tab()

    def _build_dashboard_tab(self) -> None:
        toolbar = tk.Frame(self.tab_dashboard, bg="#e2e8f0", padx=12, pady=8)
        toolbar.pack(fill="x")

        tk.Label(
            toolbar,
            text="Clique em uma vaga no mapa para Check-in ou Check-out rápido:",
            bg="#e2e8f0",
            fg=self.colors["text_dark"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        legend = tk.Frame(toolbar, bg="#e2e8f0")
        legend.pack(side="right")
        for label, color in [
            ("Livre", self.colors["success"]),
            ("Ocupada", self.colors["danger"]),
            ("Manutenção", self.colors["warning"]),
        ]:
            tk.Label(
                legend, text="■", fg=color, bg="#e2e8f0", font=("Segoe UI", 11)
            ).pack(side="left", padx=(8, 2))
            tk.Label(
                legend,
                text=label,
                fg=self.colors["text_dark"],
                bg="#e2e8f0",
                font=("Segoe UI", 9),
            ).pack(side="left")

        # Área rolável para os cards de vagas
        canvas_container = tk.Frame(self.tab_dashboard, bg=self.colors["bg_card"])
        canvas_container.pack(fill="both", expand=True, padx=12, pady=12)

        self.map_canvas = tk.Canvas(
            canvas_container, bg=self.colors["bg_card"], highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            canvas_container, orient="vertical", command=self.map_canvas.yview
        )
        self.map_inner = tk.Frame(self.map_canvas, bg=self.colors["bg_card"])

        self.map_inner.bind(
            "<Configure>",
            lambda e: self.map_canvas.configure(
                scrollregion=self.map_canvas.bbox("all")
            ),
        )
        self.map_canvas.create_window((0, 0), window=self.map_inner, anchor="nw")
        self.map_canvas.configure(yscrollcommand=scrollbar.set)

        self.map_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_manage_tab(self) -> None:
        # Filtros superiores
        filter_bar = tk.Frame(self.tab_manage, bg="#e2e8f0", padx=12, pady=8)
        filter_bar.pack(fill="x")

        tk.Label(
            filter_bar, text="Buscar:", bg="#e2e8f0", font=("Segoe UI", 9, "bold")
        ).pack(side="left")
        self.search_var = tk.StringVar()
        entry_search = ttk.Entry(filter_bar, textvariable=self.search_var, width=22)
        entry_search.pack(side="left", padx=(6, 14))
        entry_search.bind("<KeyRelease>", lambda e: self.controller.apply_filters())

        tk.Label(
            filter_bar, text="Status:", bg="#e2e8f0", font=("Segoe UI", 9, "bold")
        ).pack(side="left")
        self.filter_status_var = tk.StringVar(value="TODOS")
        cb_status = ttk.Combobox(
            filter_bar,
            textvariable=self.filter_status_var,
            values=["TODOS", "FREE", "OCCUPIED", "MAINTENANCE"],
            width=14,
            state="readonly",
        )
        cb_status.pack(side="left", padx=(6, 14))
        cb_status.bind(
            "<<ComboboxSelected>>", lambda e: self.controller.apply_filters()
        )

        tk.Label(
            filter_bar, text="Tipo:", bg="#e2e8f0", font=("Segoe UI", 9, "bold")
        ).pack(side="left")
        self.filter_type_var = tk.StringVar(value="TODOS")
        cb_type = ttk.Combobox(
            filter_bar,
            textvariable=self.filter_type_var,
            values=["TODOS"] + ConfigBuilder.VEHICLE_TYPES,
            width=14,
            state="readonly",
        )
        cb_type.pack(side="left", padx=(6, 14))
        cb_type.bind("<<ComboboxSelected>>", lambda e: self.controller.apply_filters())

        # Split: Tabela à esquerda | Formulário CRUD à direita
        content = tk.Frame(self.tab_manage, bg=self.colors["bg_card"], padx=12, pady=12)
        content.pack(fill="both", expand=True)

        # Tabela
        table_frame = tk.Frame(content, bg=self.colors["bg_card"])
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 12))

        cols = ("code", "spot_type", "status", "plate", "entry_time", "notes")
        self.spots_tree = ttk.Treeview(
            table_frame, columns=cols, show="headings", selectmode="browse"
        )
        headers = [
            ("code", "VAGA", 70),
            ("spot_type", "TIPO", 110),
            ("status", "STATUS", 100),
            ("plate", "PLACA", 95),
            ("entry_time", "ENTRADA", 145),
            ("notes", "OBSERVAÇÕES", 180),
        ]
        for col, title, width in headers:
            self.spots_tree.heading(col, text=title)
            self.spots_tree.column(col, width=width, anchor="w")

        tree_scroll = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.spots_tree.yview
        )
        self.spots_tree.configure(yscrollcommand=tree_scroll.set)
        self.spots_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        self.spots_tree.bind("<<TreeviewSelect>>", self.controller.on_spot_selected)

        # Formulário lateral (Insert / Update / Delete / Check-in / Check-out)
        form = tk.LabelFrame(
            content,
            text=" Cadastro & Operações da Vaga ",
            bg="#ffffff",
            fg=self.colors["text_dark"],
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=12,
            width=300,
        )
        form.pack(side="right", fill="y")
        form.pack_propagate(False)

        self.form_code = tk.StringVar()
        self.form_type = tk.StringVar(value=ConfigBuilder.VEHICLE_TYPES[0])
        self.form_status = tk.StringVar(value="FREE")
        self.form_plate = tk.StringVar()
        self.form_notes = tk.StringVar()

        self._add_form_field(
            form,
            "Código da Vaga (ex: V21):",
            ttk.Entry(form, textvariable=self.form_code),
        )
        self._add_form_field(
            form,
            "Tipo de Vaga:",
            ttk.Combobox(
                form,
                textvariable=self.form_type,
                values=ConfigBuilder.VEHICLE_TYPES,
                state="readonly",
            ),
        )
        self._add_form_field(
            form,
            "Status (Update):",
            ttk.Combobox(
                form,
                textvariable=self.form_status,
                values=ConfigBuilder.SPOT_STATUSES,
                state="readonly",
            ),
        )
        self._add_form_field(
            form, "Observações:", ttk.Entry(form, textvariable=self.form_notes)
        )

        btn_grid = tk.Frame(form, bg="#ffffff")
        btn_grid.pack(fill="x", pady=(10, 6))

        tk.Button(
            btn_grid,
            text="+ Inserir Vaga",
            bg=self.colors["success"],
            fg="#fff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=6,
            cursor="hand2",
            command=self.controller.handle_insert_spot,
        ).pack(fill="x", pady=3)
        tk.Button(
            btn_grid,
            text="✎ Atualizar Vaga",
            bg=self.colors["primary"],
            fg="#fff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=6,
            cursor="hand2",
            command=self.controller.handle_update_spot,
        ).pack(fill="x", pady=3)
        tk.Button(
            btn_grid,
            text="🗑 Excluir Vaga",
            bg=self.colors["danger"],
            fg="#fff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=6,
            cursor="hand2",
            command=self.controller.handle_delete_spot,
        ).pack(fill="x", pady=3)
        tk.Button(
            btn_grid,
            text="Limpar Campos",
            bg="#64748b",
            fg="#fff",
            relief="flat",
            font=("Segoe UI", 9),
            pady=5,
            cursor="hand2",
            command=self.clear_form,
        ).pack(fill="x", pady=(3, 12))

        ttk.Separator(form, orient="horizontal").pack(fill="x", pady=6)
        self._add_form_field(
            form,
            "Placa (Check-in rápido):",
            ttk.Entry(form, textvariable=self.form_plate),
        )

        tk.Button(
            form,
            text="↳ Registrar Entrada",
            bg="#0f766e",
            fg="#fff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=6,
            cursor="hand2",
            command=self.controller.handle_check_in_from_form,
        ).pack(fill="x", pady=3)
        tk.Button(
            form,
            text="↱ Registrar Saída / Liberar",
            bg=self.colors["warning"],
            fg="#fff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=6,
            cursor="hand2",
            command=self.controller.handle_check_out_from_form,
        ).pack(fill="x", pady=3)

    def _add_form_field(self, parent, label_text: str, widget) -> None:
        tk.Label(
            parent,
            text=label_text,
            bg="#ffffff",
            fg=self.colors["text_dark"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(6, 2))
        widget.pack(fill="x")

    def _build_logs_tab(self) -> None:
        frame = tk.Frame(self.tab_logs, bg=self.colors["bg_card"], padx=12, pady=12)
        frame.pack(fill="both", expand=True)

        cols = (
            "spot_code",
            "plate",
            "vehicle_type",
            "entry_time",
            "exit_time",
            "duration_minutes",
            "amount_charged",
        )
        self.logs_tree = ttk.Treeview(frame, columns=cols, show="headings")
        headers = [
            ("spot_code", "VAGA", 80),
            ("plate", "PLACA", 110),
            ("vehicle_type", "TIPO", 120),
            ("entry_time", "ENTRADA", 160),
            ("exit_time", "SAÍDA", 160),
            ("duration_minutes", "MINUTOS", 90),
            ("amount_charged", "VALOR COBRADO", 120),
        ]
        for col, title, width in headers:
            self.logs_tree.heading(col, text=title)
            self.logs_tree.column(col, width=width, anchor="w")

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.logs_tree.yview)
        self.logs_tree.configure(yscrollcommand=scroll.set)
        self.logs_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def _build_status_bar(self) -> None:
        self.status_var = tk.StringVar(
            value="Pronto. Banco de dados local: data/bmvc_parking.db"
        )
        bar = tk.Label(
            self,
            textvariable=self.status_var,
            bg=self.colors["bg_panel"],
            fg=self.colors["text_muted"],
            anchor="w",
            padx=18,
            pady=6,
            font=("Segoe UI", 9),
        )
        bar.pack(fill="x", side="bottom")

    # --- MÉTODOS DE ATUALIZAÇÃO DA UI ---
    def update_kpis(self, stats: dict) -> None:
        sym = ConfigBuilder.CURRENCY_SYMBOL
        self.kpi_vars["total"].set(f"{stats['total']:02d}")
        self.kpi_vars["free"].set(f"{stats['free']:02d}")
        self.kpi_vars["occupied"].set(f"{stats['occupied']:02d}")
        self.kpi_vars["maintenance"].set(f"{stats['maintenance']:02d}")
        self.kpi_vars["occupancy_rate"].set(f"{stats['occupancy_rate']:.1f}%")
        self.kpi_vars["total_revenue"].set(f"{sym} {stats['total_revenue']:.2f}")

    def render_spot_map(self, spots: list[dict]) -> None:
        for widget in self.map_inner.winfo_children():
            widget.destroy()

        columns = 5
        for idx, spot in enumerate(spots):
            r, c = divmod(idx, columns)
            status = spot["status"]

            if status == "FREE":
                bg, border, badge = (
                    self.colors["success_bg"],
                    self.colors["success"],
                    "LIVRE",
                )
                detail = spot["spot_type"]
            elif status == "OCCUPIED":
                bg, border, badge = (
                    self.colors["danger_bg"],
                    self.colors["danger"],
                    spot["current_plate"],
                )
                detail = (spot["entry_time"] or "").replace("T", " ")[
                    11:16
                ] or "Ocupada"
            else:
                bg, border, badge = (
                    self.colors["warning_bg"],
                    self.colors["warning"],
                    "MANUTENÇÃO",
                )
                detail = spot["spot_type"]

            card = tk.Frame(
                self.map_inner,
                bg=bg,
                width=210,
                height=105,
                highlightthickness=2,
                highlightbackground=border,
                cursor="hand2",
            )
            card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)

            lbl_code = tk.Label(
                card,
                text=spot["code"],
                bg=bg,
                fg=self.colors["text_dark"],
                font=("Segoe UI", 13, "bold"),
            )
            lbl_code.pack(anchor="w", padx=12, pady=(10, 2))

            lbl_badge = tk.Label(
                card,
                text=badge,
                bg=border,
                fg="#ffffff",
                font=("Segoe UI", 9, "bold"),
                padx=8,
                pady=2,
            )
            lbl_badge.pack(anchor="w", padx=12, pady=2)

            lbl_detail = tk.Label(
                card, text=detail, bg=bg, fg="#334155", font=("Segoe UI", 9)
            )
            lbl_detail.pack(anchor="w", padx=12, pady=(4, 8))

            for w in (card, lbl_code, lbl_badge, lbl_detail):
                w.bind(
                    "<Button-1>", lambda e, s=spot: self.controller.on_map_card_click(s)
                )

    def render_spots_table(self, spots: list[dict]) -> None:
        self.spots_tree.delete(*self.spots_tree.get_children())
        for s in spots:
            entry_str = (s["entry_time"] or "-").replace("T", " ")
            plate_str = s["current_plate"] or "-"
            self.spots_tree.insert(
                "",
                "end",
                values=(
                    s["code"],
                    s["spot_type"],
                    s["status"],
                    plate_str,
                    entry_str,
                    s.get("notes") or "",
                ),
            )

    def render_logs_table(self, logs: list[dict]) -> None:
        sym = ConfigBuilder.CURRENCY_SYMBOL
        self.logs_tree.delete(*self.logs_tree.get_children())
        for log in logs:
            self.logs_tree.insert(
                "",
                "end",
                values=(
                    log["spot_code"],
                    log["plate"],
                    log["vehicle_type"],
                    log["entry_time"].replace("T", " "),
                    log["exit_time"].replace("T", " "),
                    log["duration_minutes"],
                    f"{sym} {log['amount_charged']:.2f}",
                ),
            )

    def clear_form(self) -> None:
        self.form_code.set("")
        self.form_type.set(ConfigBuilder.VEHICLE_TYPES[0])
        self.form_status.set("FREE")
        self.form_plate.set("")
        self.form_notes.set("")

    def set_status(self, msg: str) -> None:
        self.status_var.set(msg)

    def show_info(self, title: str, msg: str) -> None:
        messagebox.showinfo(title, msg, parent=self)

    def show_error(self, title: str, msg: str) -> None:
        messagebox.showerror(title, msg, parent=self)

    def ask_confirm(self, title: str, msg: str) -> bool:
        return messagebox.askyesno(title, msg, parent=self)
