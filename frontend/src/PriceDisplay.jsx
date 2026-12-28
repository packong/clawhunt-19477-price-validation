import React from "react";

export default function PriceDisplay({ listPrice, discountPrice }) {
  // BUG: raw numbers are rendered, so 9.9 shows as "9.9" not "9.90".
  return (
    <p>
      <span data-testid="list-price">{listPrice}</span>
      {" / "}
      <span data-testid="discount-price">{discountPrice}</span>
    </p>
  );
}
