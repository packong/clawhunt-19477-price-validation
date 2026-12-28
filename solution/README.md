# Reference solution — root causes and fixes

This directory contains the complete corrected files. Each defect in
the baseline (`../backend/`, `../frontend/`) and its fix:

## Backend

1. **No price validation** (`backend/models.py`): the baseline models
   accepted any numbers, so a discount price above the list price,
   negative prices, `NaN`/`Infinity`, and blank names were all stored.
   Fix (`solution/backend/models.py`): Pydantic validators reject
   blank/whitespace-only names, non-finite or negative prices (zero
   stays legal), and `discount_price > list_price`. FastAPI returns
   these as HTTP `422`.
2. **Partial updates were never re-validated** (`backend/main.py`):
   lowering only `list_price` below the stored `discount_price` was
   silently accepted. Fix (`solution/backend/main.py`): the partial
   body is merged into the stored product and the merged result is
   validated as a whole; an invalid merge returns `422` and leaves
   the stored product unchanged.
3. **Shared mutable state** (`backend/main.py`): every product row
   referenced one shared dict, so creating or updating one product
   rewrote the others. Fix: each product is stored as its own dict
   copy, so products are fully isolated.
4. **Stale update response** (`backend/main.py`): the update handler
   captured a snapshot before applying the change and returned it, so
   callers kept seeing the old price. Fix: the freshly stored values
   are returned, matching a subsequent `GET`.
5. **422 turned into 500 for non-finite input**: the default
   validation-error payload echoes the offending input, which is not
   JSON-serialisable when the input is `NaN`/`Infinity`. Fix: a
   sanitised `422` handler returns only `loc`/`msg`/`type` per error.

## Frontend

6. **422 responses were silently ignored**
   (`frontend/src/ProductForm.jsx`): the user never learned the price
   was rejected. Fix (`solution/frontend/src/ProductForm.jsx`): a
   `422` response sets a visible error rendered with `role="alert"`.
7. **Displayed price never refreshed after success**
   (`frontend/src/ProductForm.jsx`): the old price stayed on screen.
   Fix: on success the displayed product is replaced with the API
   response body, so the server-returned (possibly normalised) price
   is what is shown.
8. **Raw number formatting** (`frontend/src/PriceDisplay.jsx`): `9.9`
   rendered as `9.9`. Fix
   (`solution/frontend/src/PriceDisplay.jsx`): prices render with
   exactly two decimals (`9.90`, `5.00`).

The submit button is disabled while a submission is in flight in both
the baseline and the solution, preventing double submits.

## Verification

See `../README.md` for the exact commands and `../artifacts/` for the
raw fail-before / pass-after output: the buggy baseline fails the
verifier, this reference solution passes all backend and frontend
tests.
