"""Simple durable CSV and JSON storage for GreenBasket."""
import csv
import json
from pathlib import Path


class Storage:
    def __init__(self, directory="data"):
        self.path = Path(directory)
        self.path.mkdir(parents=True, exist_ok=True)

    def load_csv(self, name):
        path = self.path / f"{name}.csv"
        if not path.exists(): return []
        try:
            with path.open(newline="", encoding="utf-8") as f: return list(csv.DictReader(f))
        except (OSError, csv.Error): return []

    def save_csv(self, name, rows, fields):
        with (self.path / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)

    def load_json(self, name):
        try:
            with (self.path / f"{name}.json").open(encoding="utf-8") as f: return json.load(f)
        except (OSError, json.JSONDecodeError): return []

    def save_json(self, name, rows):
        with (self.path / f"{name}.json").open("w", encoding="utf-8") as f: json.dump(rows, f, indent=2)
