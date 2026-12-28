# Product Price Validation — Bug-Fix Benchmark

A self-contained FastAPI + React defect-fix task about product price
validation and stale-price refresh. No external services are required:
the backend keeps products in memory and starts empty; seed data is
created through the public API as shown below.

## Layout

- `TASK.md` — task statement, routes, examples and acceptance criteria.
- `backend/` — buggy FastAPI baseline (`main.py`, `models.py`,
  `requirements.txt`).
- `frontend/` — buggy React baseline (`index.html`, `vite.config.js`,
  `vitest.config.js`, `package.json`, `src/main.jsx`,
  `src/ProductForm.jsx`, `src/PriceDisplay.jsx`).
- `solution/` — reference solution with the complete corrected files.
- `verifier/` — behavioural tests (`test_prices.py`,
  `price_ui.test.jsx`) that only assert public HTTP and DOM behaviour.
- `artifacts/` — unedited raw output of the fail-before and pass-after
  verification runs.
- `SOURCE_AND_LICENCE.md` — originality and licence statement.

## Install and start the backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000
```

Seed one product through the public API (in-memory store, no database):

```bash
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Widget", "list_price": 100, "discount_price": 80}'
curl http://127.0.0.1:8000/products/1
```

## Install and start the frontend

```bash
cd frontend
npm install
npm run dev
```

Vite serves the editor and proxies `/products` to
`http://127.0.0.1:8000`. A production build is `npm run build` after
adding a build script, or directly `npx vite build`.

## Run the verifier

Backend, buggy baseline (expected: failures, exit code 1):

```bash
BACKEND_DIR=$PWD/backend python3 -m pytest verifier/test_prices.py -v
```

Backend, reference solution (expected: 5 passed, exit code 0):

```bash
BACKEND_DIR=$PWD/solution/backend python3 -m pytest verifier/test_prices.py -v
```

Frontend, buggy baseline (expected: failures, exit code 1), run from
the `frontend/` directory after `npm install`:

```bash
FRONTEND_DIR=$PWD npx vitest run --root .. --config frontend/vitest.config.js
```

Frontend, reference solution (expected: 4 passed, exit code 0):

```bash
FRONTEND_DIR=$PWD/../solution/frontend npx vitest run --root .. --config frontend/vitest.config.js
```

Raw unedited output of all four runs is in `artifacts/`.
