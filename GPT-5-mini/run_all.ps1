# PowerShell master runner for Windows
python Project_A_PreOptimization/data/generate_notes.py 10000
Copy-Item -Path Project_A_PreOptimization/data/notes_dataset.json -Destination Project_B_PostOptimization/data/notes_dataset.json -Force

Push-Location Project_A_PreOptimization
./run_tests.ps1
Pop-Location

Push-Location Project_B_PostOptimization
./run_tests.ps1
Pop-Location

python tools/aggregate_results.py
