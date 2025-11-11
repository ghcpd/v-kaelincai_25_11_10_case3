Write-Output "Generating datasets"
python .\generate_dataset.py 10000
python .\generate_dataset.py 150 Project_A_PreOptimization/data/notes_dataset.json Project_B_PostOptimization/data/notes_dataset.json

Write-Output "Installing dependencies for Project A"
python -m pip install -r .\Project_A_PreOptimization\requirements.txt
Write-Output "Running Project A tests"
python -m pytest -q .\Project_A_PreOptimization\tests\test_pre_opt.py

Write-Output "Installing dependencies for Project B"
python -m pip install -r .\Project_B_PostOptimization\requirements.txt
Write-Output "Running Project B tests"
python -m pytest -q .\Project_B_PostOptimization\tests\test_post_opt.py

Write-Output "Running canonical test vectors"
python .\verify_cases.py

Write-Output "Aggregating results"
python .\aggregate_results.py

Write-Output "Done. See compare_report.md"
