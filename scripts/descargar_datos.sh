#!/usr/bin/env bash
# Descarga los tres conjuntos públicos que usa `python -m cardioradar validar`.
# Son de terceros (Kaggle): revisad su licencia antes de usarlos; no se suben al repositorio.
set -euo pipefail
destino="$(dirname "$0")/../data/raw"
mkdir -p "$destino"
bajar() {  # bajar <propietario/conjunto> <nombre final>
  tmp="$(mktemp -d)"
  curl -L -s -o "$tmp/z.zip" "https://www.kaggle.com/api/v1/datasets/download/$1"
  unzip -q -o "$tmp/z.zip" -d "$tmp"
  cp "$(find "$tmp" -name '*.csv' | head -n 1)" "$destino/$2"
  rm -rf "$tmp"
  echo "ok  $2"
}
bajar amirayaa/ckd-classification-kdigo-2026-clinical-staging kaggle_kdigo.csv
bajar datcolabssnet/chronic-kidney-disease-mace-dataset        kaggle_mace.csv
bajar zara2099/chronic-disease-ehr-dataset                     kaggle_ehr.csv
