Set WshShell = CreateObject("WScript.Shell")
' Run Python Server Hidden
WshShell.Run "cmd /c python run.py", 0, False
' Wait 5 seconds for server to start
WScript.Sleep 5000
' Run SSH Tunnel Hidden
WshShell.Run "ssh -o StrictHostKeyChecking=no -i pos_key -R wangsakum:80:127.0.0.1:5000 serveo.net", 0, False
Set WshShell = Nothing
