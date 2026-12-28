import React, { useState } from "react";
import PriceDisplay from "./PriceDisplay.jsx";

export default function ProductForm({ initialProduct, onSubmit }) {
  const [product, setProduct] = useState(initialProduct);
  const [listPrice, setListPrice] = useState(String(initialProduct.list_price));
  const [discountPrice, setDiscountPrice] = useState(
    String(initialProduct.discount_price)
  );
  const [submitting, setSubmitting] = useState(false);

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
    // BUG: a 422 validation response is silently ignored, so the user
    // never learns the discount price was rejected.
    // BUG: on success the displayed product is never refreshed, so the
    // old price stays on screen after an update.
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
