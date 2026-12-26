Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\bmvc-parking-py"
WshShell.Run """C:\bmvc-parking-py\venv\Scripts\pythonw.exe"" main.py", 0, False
