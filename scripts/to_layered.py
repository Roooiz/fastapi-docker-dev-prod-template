#!/usr/bin/env python3
"""Переводит FastAPI-проект с однофайлового app/main.py на слои api и service."""

from __future__ import annotations

import argparse
from pathlib import Path


def to_pascal_case(name: str) -> str:
    parts = [p for p in name.replace("-", "_").split("_") if p]
    return "".join(part.capitalize() for part in parts)


def render_service(domain: str, class_prefix: str) -> str:
    return f'''"""Бизнес-логика для домена '{domain}'."""

from dataclasses import dataclass


@dataclass
class {class_prefix}Record:
    name: str
    description: str | None
    price: float
    tax: float | None
    total_price: float


class {class_prefix}Service:
    """Инкапсулирует бизнес-правила для домена '{domain}'."""

    def get_info(self, item_id: int, q: str | None = None) -> dict[str, int | str | None]:
        return {{"item_id": item_id, "q": q}}

    def create(
        self,
        name: str,
        description: str | None,
        price: float,
        tax: float | None,
    ) -> {class_prefix}Record:
        total_price = price + (tax or 0.0)
        return {class_prefix}Record(
            name=name,
            description=description,
            price=price,
            tax=tax,
            total_price=total_price,
        )
'''


def render_api(domain: str, class_prefix: str) -> str:
    return f'''"""HTTP-слой (запросы, ответы, статус-коды) для домена '{domain}'."""

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from app.service.{domain} import {class_prefix}Service

router = APIRouter(prefix="/{domain}", tags=["{domain}"])


class {class_prefix}Create(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


class {class_prefix}Response(BaseModel):
    message: str
    item: {class_prefix}Create
    total_price: float


def get_{domain}_service() -> {class_prefix}Service:
    return {class_prefix}Service()


@router.get("/{{item_id}}")
def read_{domain}(
    item_id: int,
    q: str | None = None,
    service: {class_prefix}Service = Depends(get_{domain}_service),
):
    return service.get_info(item_id=item_id, q=q)


@router.post("/", response_model={class_prefix}Response, status_code=status.HTTP_201_CREATED)
def create_{domain}(
    payload: {class_prefix}Create,
    service: {class_prefix}Service = Depends(get_{domain}_service),
):
    record = service.create(
        name=payload.name,
        description=payload.description,
        price=payload.price,
        tax=payload.tax,
    )
    return {class_prefix}Response(
        message="{class_prefix} successfully created",
        item=payload,
        total_price=record.total_price,
    )
'''


def render_api_init(domains: list[str]) -> str:
    imports = "\n".join(f"from app.api.{d} import router as {d}_router" for d in domains)
    includes = "\n".join(f"api_router.include_router({d}_router)" for d in domains)
    return f'''"""Агрегация роутеров API-слоя."""

from fastapi import APIRouter

{imports}

api_router = APIRouter()

{includes}
'''


def render_main_layered(title: str, version: str) -> str:
    return f'''from fastapi import FastAPI

from app.api import api_router

app = FastAPI(title="{title}", version="{version}")


@app.get("/")
def read_root():
    return {{"message": "Hello, FastAPI!", "status": "active"}}


app.include_router(api_router)
'''


def discover_domains(api_dir: Path, current_domain: str) -> list[str]:
    domains: list[str] = []
    if api_dir.exists():
        for file in sorted(api_dir.glob("*.py")):
            if file.stem != "__init__":
                domains.append(file.stem)
    if current_domain not in domains:
        domains.append(current_domain)
    return domains


def write_file(path: Path, content: str, force: bool) -> str:
    if path.exists() and not force:
        return f"skip (exists): {path}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"wrote: {path}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Разворачивает слои api и service в FastAPI-проекте.")
    parser.add_argument(
        "domain",
        nargs="?",
        default="items",
        help="Имя домена в snake_case (по умолчанию: items)",
    )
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
        "--force",
        action="store_true",
        help="Перезаписывать существующие файлы доменов",
    )
    args = parser.parse_args()

    domain = args.domain.strip().lower().replace("-", "_")
    if not domain or not domain.isidentifier():
        raise SystemExit(f"Некорректное имя домена: {args.domain!r}")

    class_prefix = to_pascal_case(domain)
    app_dir = args.root / "app"
    api_dir = app_dir / "api"
    service_dir = app_dir / "service"

    print(write_file(app_dir / "__init__.py", "", force=False))
    print(write_file(service_dir / "__init__.py", "", force=False))
    print(write_file(service_dir / f"{domain}.py", render_service(domain, class_prefix), args.force))
    print(write_file(api_dir / f"{domain}.py", render_api(domain, class_prefix), args.force))

    domains = discover_domains(api_dir, domain)
    print(write_file(api_dir / "__init__.py", render_api_init(domains), force=True))
    print(write_file(app_dir / "main.py", render_main_layered(args.title, args.version), force=True))


if __name__ == "__main__":
    main()
