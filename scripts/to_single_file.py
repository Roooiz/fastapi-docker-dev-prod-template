#!/usr/bin/env python3
"""Возвращает проект к исходному однофайловому app/main.py без слоёв api и service."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def render_original_main(title: str, version: str) -> str:
    return f'''from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="{title}", version="{version}")


# Модель для POST-запросов
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


@app.get("/")
def read_root():
    return {{"message": "Hello, FastAPI!", "status": "active"}}


@app.get("/items/{{item_id}}")
def read_item(item_id: int, q: str | None = None):
    return {{"item_id": item_id, "q": q}}


@app.post("/items/")
def create_item(item: Item):
    # Добавим простую бизнес-логику (например, расчет итоговой цены)
    total_price = item.price + (item.tax or 0.0)
    return {{
        "message": "Item successfully created",
        "item": item,
        "total_price": total_price,
    }}
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Возвращает однофайловый app/main.py и удаляет слои.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Корень проекта (по умолчанию текущая директория)",
    )
    parser.add_argument(
        "--title",
        default="FastAPI Dev Sandbox",
        help="Заголовок FastAPI в app/main.py",
    )
    parser.add_argument(
        "--version",
        default="1.0.0",
        help="Версия приложения в app/main.py",
    )
    parser.add_argument(
        "--keep-dirs",
        action="store_true",
        help="Не удалять каталоги app/api и app/service, а только очистить их содержимое",
    )
    args = parser.parse_args()

    app_dir = args.root / "app"
    app_dir.mkdir(parents=True, exist_ok=True)
    main_path = app_dir / "main.py"
    main_path.write_text(render_original_main(args.title, args.version), encoding="utf-8")
    print(f"restored: {main_path}")

    init_file = app_dir / "__init__.py"
    if init_file.exists():
        init_file.unlink()
        print(f"removed: {init_file}")

    for layer_name in ("api", "service"):
        layer_dir = app_dir / layer_name
        if not layer_dir.exists():
            continue
        if args.keep_dirs:
            for child in layer_dir.iterdir():
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
            print(f"cleaned: {layer_dir}")
        else:
            shutil.rmtree(layer_dir)
            print(f"removed: {layer_dir}")


if __name__ == "__main__":
    main()
