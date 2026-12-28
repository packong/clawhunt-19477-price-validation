from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from models import ProductIn, ProductOut, ProductUpdate

app = FastAPI(title="Product Price Service")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Return a sanitised 422 body: the default error payload echoes the
    # offending input, which is not JSON-serialisable when the input is
    # NaN/Infinity and would otherwise turn the 422 into a 500.
    detail = [
        {"loc": list(error["loc"]), "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})

# Each product is stored as its own dict copy, so products never share
# mutable state with each other.
_products = {}
_next_id = 1


@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(payload: ProductIn):
    global _next_id
    product = {
        "id": _next_id,
        "name": payload.name,
        "list_price": payload.list_price,
        "discount_price": payload.discount_price,
    }
    _products[_next_id] = product
    _next_id += 1
    return dict(product)


@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int):
    if product_id not in _products:
        raise HTTPException(status_code=404, detail="product not found")
    return dict(_products[product_id])


@app.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductUpdate):
    if product_id not in _products:
        raise HTTPException(status_code=404, detail="product not found")
    # Merge the partial update into the stored product, then validate
    # the merged result as a whole: lowering only list_price below the
    # existing discount_price must be rejected with 422. Constructing
    # ProductIn raises a validation error that FastAPI returns as 422
    # only for request models, so validate explicitly here.
    merged = {**_products[product_id], **payload.model_dump(exclude_unset=True)}
    try:
        validated = ProductIn(
            name=merged["name"],
            list_price=merged["list_price"],
            discount_price=merged["discount_price"],
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    product = {
        "id": product_id,
        "name": validated.name,
        "list_price": validated.list_price,
        "discount_price": validated.discount_price,
    }
    _products[product_id] = product
    # Return the freshly stored values, never a pre-update snapshot.
    return dict(product)
