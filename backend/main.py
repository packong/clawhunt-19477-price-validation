from fastapi import FastAPI, HTTPException

from models import ProductIn, ProductOut, ProductUpdate

app = FastAPI(title="Product Price Service (buggy baseline)")

# BUG: every product row references the same shared dict, so creating or
# updating one product silently rewrites the prices of all the others.
_shared = {"id": 0, "name": "", "list_price": 0.0, "discount_price": 0.0}
_products = {}
_next_id = 1


@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(payload: ProductIn):
    global _next_id
    # BUG: no validation at all. A discount price above the list price,
    # zero prices and negative prices are all accepted.
    _shared.update(
        id=_next_id,
        name=payload.name,
        list_price=payload.list_price,
        discount_price=payload.discount_price,
    )
    _products[_next_id] = _shared
    _next_id += 1
    return dict(_shared)


@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int):
    if product_id not in _products:
        raise HTTPException(status_code=404, detail="product not found")
    return dict(_products[product_id])


@app.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductUpdate):
    if product_id not in _products:
        raise HTTPException(status_code=404, detail="product not found")
    # BUG: the stale snapshot is captured before the update and returned,
    # so callers keep seeing the old price after a successful update.
    # BUG: merged values are never validated, so lowering only the list
    # price below the existing discount price is silently accepted.
    stale = dict(_products[product_id])
    merged = {**stale, **payload.model_dump(exclude_unset=True)}
    _shared.update(
        id=product_id,
        name=merged["name"],
        list_price=merged["list_price"],
        discount_price=merged["discount_price"],
    )
    _products[product_id] = _shared
    return stale
