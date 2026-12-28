import React from "react";

export default function PriceDisplay({ listPrice, discountPrice }) {
  return (
    <p>
      <span data-testid="list-price">{Number(listPrice).toFixed(2)}</span>
      {" / "}
      <span data-testid="discount-price">
        {Number(discountPrice).toFixed(2)}
      </span>
    </p>
  );
}
