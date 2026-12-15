#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# == 0 ]]; then
  python scripts/sample.py
  echo "Sampel sintetis disiapkan."
  exit
fi
mkdir -p data/raw
for name in owid-covid-data.csv WHO-COVID-19-global-data.csv.xls country_vaccinations.csv.xls dashboard_data.csv metrik_model.csv; do
  if [[ -f "$1/$name" ]]; then
    cp -n "$1/$name" data/raw/
    echo "Periksa data/raw/$name"
  else
    echo "Tidak ditemukan di folder sumber: $name"
  fi
done
