from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
import logging

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True

items_db = {}

@app.get("/")
def read_root():
    return {"message": "Hello, this is my first API"}

@app.post("/items/")
def create_item(item: Item):
    items_db[item.name] = item
    logger.info(f"Item created: {item.name}")
    return {"received": item, "total_price_with_tax": item.price * 1.18}

@app.get("/items/{item_id}")
def get_item(item_id: str):
    try:
        item = items_db[item_id]
        logger.info(f"Item fetched: {item_id}")
        return item
    except KeyError:
        logger.error(f"Item not found: {item_id}")
        raise HTTPException(status_code=404, detail="Item not found")

@app.get("/items/{item_id}/discount")
def get_discounted_price(item_id: str, discount_percent: float):
    try:
        item = items_db[item_id]
        if discount_percent >= 100:
            raise ValueError("Discount cannot be 100% or more")
        final_price = item.price - (item.price * discount_percent / 100)
        logger.info(f"Discount applied to {item_id}: {discount_percent}%")
        return {"item": item_id, "final_price": final_price}
    except KeyError:
        logger.error(f"Item not found: {item_id}")
        raise HTTPException(status_code=404, detail="Item not found")
    except ValueError as e:
        logger.error(f"Invalid discount for {item_id}: {e}")
        raise HTTPException(status_code=400, detail=str(e))
       
@app.get("/search/")
def search_items(keyword: str, limit: int = 10):
    return {"keyword": keyword, "limit": limit}