default:
    @just --list

export PYTHONPATH := "src"

lint:
    nix-shell --run "ruff check src/ tests/"

fmt:
    nix-shell --run "ruff format src/ tests/"

test:
    nix-shell --run "PYTHONPATH=src pytest -v"

e2e:
    nix-shell --run "PYTHONPATH=src pytest -v tests/"

run *ARGS:
    nix-shell --run "PYTHONPATH=src python -m olog {{ARGS}}"
