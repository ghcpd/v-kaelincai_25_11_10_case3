# PowerShell version for Windows
$proc = Start-Process -FilePath python -ArgumentList 'src/app_pre.py' -NoNewWindow -PassThru
Start-Sleep -Seconds 1
python tests/test_pre_opt.py
Stop-Process -Id $proc.Id -ErrorAction SilentlyContinue
