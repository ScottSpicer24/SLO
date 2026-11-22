# Spicer Life Organizer (SLO)
Life organizer for me. Right now is in dev, first will be a budgets components.

After pulling install backend dependencies:
```PowerShell
cd be
python -m venv .venv
.venv\Scripts\Activate.ps1 # Start virtual env
python -m pip install -r ../requirements-dev.txt
```

running test (with venv active!):
```PowerShell
python -m pytest    # all tests
python -m pytest tests\shared\test_passwords.py   # one file
python -m pytest -v     # verbose
```

General BE endpoing creation workflow:
1. __Model__ — `shared/models/table.py` (dataclass - just a data shape)
2. __Repo + it's test__ — write `tests/shared/test_table.py` --> `shared/db/repos/table.py` 
3. __Utils + it's test__ *(only if needed)* — `tests/shared/test_feat_util.py` --> `shared/utils/feat_util.py` 
4. __Handler test + fixture__ — add `tests/fixtures/feature.json` --> `tests/functions/test_feature.py`
5. __Handler__ — `src/functions/feature/handler.py` (thin: parse, validate, call repo, respond)
6. __Run full suite__ — `python -m pytest -v`
