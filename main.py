# -*- coding: utf-8 -*-
"""
Projeto: bmvc-parking-py (Versão Desktop GUI)
Padrão: Arquitetura B+MVC (Builder, Model, View, Controller)
Ponto de entrada da aplicação.
"""

from app.builder.database_builder import DatabaseBuilder
from app.controller.parking_controller import ParkingController


def main() -> None:
    DatabaseBuilder.initialize_database()
    app = ParkingController()
    app.run()


if __name__ == "__main__":
    main()
