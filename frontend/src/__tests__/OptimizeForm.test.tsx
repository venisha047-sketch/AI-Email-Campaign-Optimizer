import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import OptimizePage from "../pages/OptimizePage";

jest.mock("../hooks/useOptimize", () => ({
  useGenerateOptimization: () => ({
    isPending: false,
    mutateAsync: jest.fn()
  })
}));

test("shows validation messages when required fields are empty", async () => {
  const user = userEvent.setup();
  render(
    <MemoryRouter>
      <OptimizePage />
    </MemoryRouter>
  );

  await user.clear(screen.getByLabelText(/Campaign Name/i));
  await user.clear(screen.getByLabelText(/Campaign Goal/i));
  await user.clear(screen.getByLabelText(/Key Offer/i));
  await user.click(screen.getByRole("button", { name: /Generate Optimization/i }));

  expect(screen.getByText(/Campaign name is required/i)).toBeInTheDocument();
  expect(screen.getByText(/Campaign goal should be at least 10 characters/i)).toBeInTheDocument();
});

