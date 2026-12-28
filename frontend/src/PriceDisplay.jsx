import React from "react";

export default function PriceDisplay({ listPrice, discountPrice }) {
  return (
    <p>
      <span data-testid="list-price">{listPrice}</span>
      {" / "}
      <span data-testid="discount-price">{discountPrice}</span>
    </p>
  );
}
