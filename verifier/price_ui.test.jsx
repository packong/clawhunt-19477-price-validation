import React from "react";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

afterEach(() => cleanup());
import ProductForm from "@app/ProductForm.jsx";
import PriceDisplay from "@app/PriceDisplay.jsx";

const initial = { id: 1, name: "Widget", list_price: 100, discount_price: 80 };

describe("product price UI", () => {
  it("shows a role=alert error when the API rejects prices with 422", async () => {
    const onSubmit = vi.fn(async () => ({
      status: 422,
      body: { detail: "discount_price must not exceed list_price" },
    }));
    render(<ProductForm initialProduct={initial} onSubmit={onSubmit} />);
    fireEvent.change(screen.getByLabelText("Discount price"), {
      target: { value: "120" },
    });
    fireEvent.click(screen.getByText("Save prices"));
    const alert = await screen.findByRole("alert");
    expect(alert.textContent).toContain("discount");
  });

  it("disables the submit button while a submission is in flight", async () => {
    let resolveSubmit;
    const onSubmit = vi.fn(
      () => new Promise((resolve) => { resolveSubmit = resolve; })
    );
    render(<ProductForm initialProduct={initial} onSubmit={onSubmit} />);
    fireEvent.click(screen.getByText("Save prices"));
    await waitFor(() =>
      expect(screen.getByText("Save prices").disabled).toBe(true)
    );
    resolveSubmit({ status: 200, body: initial });
    await waitFor(() =>
      expect(screen.getByText("Save prices").disabled).toBe(false)
    );
  });

  it("shows the fresh price returned after a successful update", async () => {
    // The API returns 59.99 although 60 was typed: the display must
    // show the returned value, not the locally entered one.
    const onSubmit = vi.fn(async () => ({
      status: 200,
      body: { id: 1, name: "Widget", list_price: 100, discount_price: 59.99 },
    }));
    render(<ProductForm initialProduct={initial} onSubmit={onSubmit} />);
    fireEvent.change(screen.getByLabelText("Discount price"), {
      target: { value: "60" },
    });
    fireEvent.click(screen.getByText("Save prices"));
    await waitFor(() =>
      expect(screen.getByTestId("discount-price").textContent).toBe("59.99")
    );
  });

  it("formats prices with exactly two decimals", () => {
    render(<PriceDisplay listPrice={9.9} discountPrice={5} />);
    expect(screen.getByTestId("list-price").textContent).toBe("9.90");
    expect(screen.getByTestId("discount-price").textContent).toBe("5.00");
  });
});
