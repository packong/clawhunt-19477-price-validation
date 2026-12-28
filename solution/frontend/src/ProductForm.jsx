import React, { useState } from "react";
import PriceDisplay from "./PriceDisplay.jsx";

export default function ProductForm({ initialProduct, onSubmit }) {
  const [product, setProduct] = useState(initialProduct);
  const [listPrice, setListPrice] = useState(String(initialProduct.list_price));
  const [discountPrice, setDiscountPrice] = useState(
    String(initialProduct.discount_price)
  );
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    if (submitting) return;
    setSubmitting(true);
    try {
      const response = await onSubmit({
        name: product.name,
        list_price: Number(listPrice),
        discount_price: Number(discountPrice),
      });
    if (response.status === 422) {
      const detail =
        response.body && response.body.detail
          ? JSON.stringify(response.body.detail)
          : "discount_price must not exceed list_price";
      setError(`Price validation failed: ${detail}`);
      return response;
    }
    setError("");
    if (response.body) {
      setProduct(response.body);
    }
    return response;
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <PriceDisplay
        listPrice={product.list_price}
        discountPrice={product.discount_price}
      />
      {error ? <div role="alert">{error}</div> : null}
      <label>
        List price
        <input
          aria-label="List price"
          value={listPrice}
          onChange={(e) => setListPrice(e.target.value)}
        />
      </label>
      <label>
        Discount price
        <input
          aria-label="Discount price"
          value={discountPrice}
          onChange={(e) => setDiscountPrice(e.target.value)}
        />
      </label>
      <button type="submit" disabled={submitting}>
        Save prices
      </button>
    </form>
  );
}
