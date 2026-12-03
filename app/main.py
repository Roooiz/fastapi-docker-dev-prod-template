from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="FastAPI Dev Sandbox", version="1.0.0")


# Модель для POST-запросов
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!", "status": "active"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@app.post("/items/")
def create_item(item: Item):
    # Добавим простую бизнес-логику (например, расчет итоговой цены)
    total_price = item.price + (item.tax or 0.0)
    return {
        "message": "Item successfully created",
        "item": item,
        "total_price": total_price,
    }
