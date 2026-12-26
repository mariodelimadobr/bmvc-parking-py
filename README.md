# bmvc-parking-py

Sistema Desktop de monitoramento e gestão de vagas de estacionamento desenvolvido em Python (**Tkinter + SQLite3**) seguindo estritamente a arquitetura **B+MVC** (**Builder**, **Model**, **View**, **Controller**).

Projeto zero dependências externas — construído 100% com a biblioteca padrão do Python.

---

## Arquitetura & Estrutura do Projeto

Todas as camadas da metodologia **B+MVC** estão organizadas dentro do pacote `app/`, mantendo a raiz do projeto limpa e padronizada:

```text
bmvc-parking-py/
├── app/
│   ├── __init__.py
│   ├── builder/
│   │   ├── __init__.py
│   │   ├── config_builder.py      # Configurações globais, paleta de cores e caminhos
│   │   ├── database_builder.py    # Conexão SQLite, criação/migração e seed inicial
│   │   └── pricing_builder.py     # Validação de placas/vagas e cálculo tarifário
│   ├── controller/
│   │   ├── __init__.py
│   │   └── parking_controller.py  # Orquestração entre View (GUI), Model e Builder
│   ├── model/
│   │   ├── __init__.py
│   │   └── spot_model.py          # CRUD de vagas, Check-in/Check-out e estatísticas
│   └── view/
│       ├── __init__.py
│       └── parking_view.py        # Interface Desktop (Tkinter): Dashboard, CRUD e Logs
├── data/
│   └── bmvc_parking.db            # Banco SQLite criado automaticamente na 1ª execução
├── .gitignore
├── main.py                        # Ponto de entrada da aplicação
├── README.md
├── requirements.txt
└── start_parking.vbs              # (Opcional) Inicializador silencioso no Windows
```

---

## Funcionalidades

- **Dashboard com KPIs em Tempo Real:** Exibe total de vagas, livres, ocupadas, em manutenção, taxa de ocupação (%) e receita acumulada.
- **Mapa Visual Interativo:** Grade de cards coloridos por status (`FREE`, `OCCUPIED`, `MAINTENANCE`).
  - Clique em uma vaga **livre** para registrar **Check-in** rápido.
  - Clique em uma vaga **ocupada** para realizar **Check-out** com cálculo automático da tarifa.
- **Gerenciamento de Vagas (CRUD):**
  - **Insert:** Cadastro de novas vagas com validação de código único.
  - **Update:** Atualização de tipo, status (`FREE` / `MAINTENANCE`) e observações.
  - **Delete:** Exclusão segura (bloqueada caso a vaga esteja ocupada).
  - **Filtros em tempo real:** Busca por código, placa ou observação, além de filtros por status e tipo.
- **Histórico de Movimentações:** Tabela com todos os registros finalizados (vaga, placa, tipo, entrada, saída, minutos e valor cobrado).
- **Persistência Local Segura:** Banco de dados SQLite criado automaticamente em `data/bmvc_parking.db` com migração automática da coluna `notes`.

---

## Como Executar no Windows 11

### 1. Clonar o repositório
```powershell
git clone https://github.com/SEU-USUARIO/bmvc-parking-py.git
cd bmvc-parking-py
```

### 2. Criar e ativar o ambiente virtual (`venv`)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> **Dica:** Caso o PowerShell bloqueie a execução de scripts ao ativar o `venv`, execute uma única vez:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### 3. Iniciar a aplicação
```powershell
python main.py
```

---

## Atalho Silencioso no Windows (Sem Terminal)

Para abrir o **bmvc-parking-py** com um duplo clique na Área de Trabalho sem exibir a janela do terminal:

1. Crie um arquivo `start_parking.vbs` na raiz do projeto (`C:\bmvc-parking-py`):
   ```vbscript
   Set WshShell = CreateObject("WScript.Shell")
   WshShell.CurrentDirectory = "C:\bmvc-parking-py"
   WshShell.Run """C:\bmvc-parking-py\venv\Scripts\pythonw.exe"" main.py", 0, False
   ```
2. Clique com o botão direito em `start_parking.vbs` → **Enviar para** → **Área de trabalho (criar atalho)**.
3. Opcionalmente, personalize o ícone em **Propriedades** → **Alterar ícone...**.

---

## Personalização

Os parâmetros principais ficam centralizados em `app/builder/config_builder.py`:

| Constante | Padrão | Descrição |
| :--- | :--- | :--- |
| `DEFAULT_TOTAL_SPOTS` | `20` | Quantidade inicial de vagas criadas no seed |
| `DEFAULT_HOURLY_RATE` | `5.00` | Valor da tarifa por hora |
| `CURRENCY_SYMBOL` | `€` | Símbolo da moeda exibido na interface |
| `VEHICLE_TYPES` | `Carro`, `Moto`, `PCD / Idoso`, `Elétrico` | Categorias de vagas disponíveis |
