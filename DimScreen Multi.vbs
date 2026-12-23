' Inicia o DimScreen Multi sem janela de console.
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh  = CreateObject("WScript.Shell")
base = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = base
sh.Run "pythonw.exe """ & base & "\dimscreen_multi.py""", 0, False
