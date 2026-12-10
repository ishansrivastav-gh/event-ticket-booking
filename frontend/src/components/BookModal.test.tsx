import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { makeEvent } from "../test/factories";
import BookModal from "./BookModal";

const setup = (props: Partial<React.ComponentProps<typeof BookModal>> = {}) => {
  const onConfirm = vi.fn().mockResolvedValue(undefined);
  const onClose = vi.fn();
  render(
    <BookModal event={makeEvent({ ticket_price: 25, seats_available: 3 })} onConfirm={onConfirm} onClose={onClose} {...props} />,
  );
  return { onConfirm, onClose };
};

describe("BookModal", () => {
  it("starts at one ticket and shows the total", () => {
    setup();
    expect(screen.getByLabelText("Tickets")).toHaveTextContent("1");
    expect(screen.getByTestId("total")).toHaveTextContent("$25.00");
  });

  it("updates the total as the quantity changes", async () => {
    setup();
    await userEvent.click(screen.getByRole("button", { name: "Increase quantity" }));
    expect(screen.getByLabelText("Tickets")).toHaveTextContent("2");
    expect(screen.getByTestId("total")).toHaveTextContent("$50.00");
  });

  it("cannot go below one or above the seats available", async () => {
    setup();
    expect(screen.getByRole("button", { name: "Decrease quantity" })).toBeDisabled();
    const up = screen.getByRole("button", { name: "Increase quantity" });
    await userEvent.click(up);
    await userEvent.click(up);
    expect(screen.getByLabelText("Tickets")).toHaveTextContent("3");
    expect(up).toBeDisabled();
  });

  it("confirms with the chosen quantity", async () => {
    const { onConfirm } = setup();
    await userEvent.click(screen.getByRole("button", { name: "Increase quantity" }));
    await userEvent.click(screen.getByRole("button", { name: /confirm booking/i }));
    expect(onConfirm).toHaveBeenCalledWith(2);
  });

  it("shows the server error and stays open when booking fails", async () => {
    const onConfirm = vi.fn().mockRejectedValue(new Error("This event is sold out"));
    const { onClose } = setup({ onConfirm });
    await userEvent.click(screen.getByRole("button", { name: /confirm booking/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent("This event is sold out");
    expect(onClose).not.toHaveBeenCalled();
  });

  it("closes from the cancel button", async () => {
    const { onClose } = setup();
    await userEvent.click(screen.getByRole("button", { name: /close/i }));
    expect(onClose).toHaveBeenCalled();
  });
});
