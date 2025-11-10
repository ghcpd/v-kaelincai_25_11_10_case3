# PowerShell version for Windows
$proc = Start-Process -FilePath python -ArgumentList 'src/app_post.py' -NoNewWindow -PassThru
Start-Sleep -Seconds 1
python tests/test_post_opt.py
Stop-Process -Id $proc.Id -ErrorAction SilentlyContinue
