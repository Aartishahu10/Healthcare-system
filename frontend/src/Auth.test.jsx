import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import Auth from "./pages/Auth";
import { AuthProvider } from "./context/AuthContext";

describe("Authentication page", () => {
  it("renders login controls", () => {
    render(<MemoryRouter><AuthProvider><Auth mode="login" /></AuthProvider></MemoryRouter>);
    expect(screen.getByRole("heading", { name: "Welcome back" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Sign in" })).toBeTruthy();
  });
});
