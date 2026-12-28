import React from "react";
import { createRoot } from "react-dom/client";
import ProductForm from "./ProductForm.jsx";

const initialProduct = {
  id: 1,
  name: "Widget",
  list_price: 100,
  discount_price: 80,
};

async function submitPrices(payload) {
  const response = await fetch(`/products/${initialProduct.id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  let body = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }
  return { status: response.status, body };
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <h1>Product Price Editor</h1>
    <ProductForm initialProduct={initialProduct} onSubmit={submitPrices} />
  </React.StrictMode>
);
