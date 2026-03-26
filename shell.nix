{ pkgs ? import <nixpkgs> {} }:

let
  python = pkgs.python3.withPackages (ps: with ps; [
    pydantic
    pyyaml
    click
    graphviz
    z3-solver
    pytest
    ruff
  ]);
in
pkgs.mkShell {
  buildInputs = [
    python
    pkgs.graphviz
    pkgs.poppler-utils
    pkgs.just
  ];
}
