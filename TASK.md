# Task: Fix product price validation and stale-price refresh

## Goal

A small product price service (FastAPI backend, React frontend) has
defects around price validation and price display. Fix the backend and
frontend so every acceptance criterion below holds. The buggy baseline
is in `backend/` and `frontend/`; do not change the public routes or
field names.

## Public API

- `POST /products` with JSON
  `{"name": "Widget", "list_price": 100, "discount_price": 80}`
  returns `201` and the created product including its `id`.
- `GET /products/{id}` returns `200` and the product, or `404`.
- `PUT /products/{id}` accepts a full or partial JSON body with any of
  `name`, `list_price`, `discount_price`. Omitted fields keep their
  stored values. It returns `200` and the updated product, or `404`.
- Validation failures return HTTP `422`. Example rejected request:
  `POST /products` with
  `{"name": "Widget", "list_price": 100, "discount_price": 120}`
  must return `422` because the discount price exceeds the list price.
- A price of exactly `0` is legal (free product). Negative prices are
  illegal and must return `422`.
- Prices must be finite numbers: `NaN` and `Infinity` (including
  `-Infinity`) are illegal and must return `422`. The product `name`
  must be non-empty (a blank or whitespace-only name returns `422`).

## Acceptance criteria

1. Creating a product whose `discount_price` is greater than its
   `list_price` is rejected with `422`
   (scenario: list 100, discount 120).
2. Creating a product with `discount_price` equal to `list_price`, and
   one with a lower discount price, both succeed with `201`
   (scenarios: 50/50 and 50/49.99).
3. Updating a product returns the fresh price, and a later `GET`
   shows the same fresh price (scenario: create 100/80, update
   discount to 60, response and `GET` both show 60). A partial update
   that only lowers `list_price` below the stored `discount_price`
   is rejected with `422` and leaves the stored product unchanged
   (scenario: stored 100/60, `PUT {"list_price": 50}` returns `422`,
   `GET` still shows 100/60).
4. Zero prices are accepted with `201` (scenarios: 0/0 and 10/0);
   any negative price is rejected with `422`
   (scenarios: -10/-5 and 10/-1).
5. Products are isolated: creating a second product never changes the
   first product's name or prices (scenario: create First 100/80 and
   Second 200/150, then `GET` of the first still shows First 100/80).
6. In the React editor, a `422` response shows a visible error in an
   element with `role="alert"`; a successful update immediately shows
   the fresh price returned by the API; prices are always displayed
   with exactly two decimals (9.9 shows as 9.90, 5 shows as 5.00);
   the submit button is disabled while a submission is in flight so a
   double submit cannot happen. Keep the existing form labels
   ("List price" / "Discount price"), the `data-testid="list-price"`
   and `data-testid="discount-price"` hooks, and the `ProductForm`
   props contract (`initialProduct` / `onSubmit`) unchanged.

## Verification

`verifier/test_prices.py` contains five backend tests named
`test_reject_discount_above_list`, `test_accept_equal_and_lower`,
`test_update_returns_fresh_price`, `test_negative_and_zero_price` and
`test_second_product_isolation`. They assert only public HTTP
behaviour. `verifier/price_ui.test.jsx` checks the `422` alert, the
fresh-price display, two-decimal formatting and the disabled submit
button through the rendered DOM. The buggy baseline must fail these
tests and a correct fix must pass all of them. See `README.md` for the
exact commands and `artifacts/` for raw run output.
