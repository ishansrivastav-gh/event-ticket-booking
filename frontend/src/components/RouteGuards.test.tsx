import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { AuthContext, type AuthValue } from "../context/AuthContext";
import { AdminRoute, ProtectedRoute } from "./RouteGuards";

const value = (user: AuthValue["user"], loading = false): AuthValue => ({
  user,
  loading,
  login: async () => {},
  register: async () => {},
  logout: () => {},
});

const renderAt = (auth: AuthValue) =>
  render(
    <AuthContext.Provider value={auth}>
      <MemoryRouter initialEntries={["/secret"]}>
        <Routes>
          <Route path="/login" element={<p>login page</p>} />
          <Route path="/" element={<p>home page</p>} />
          <Route element={<ProtectedRoute />}>
            <Route path="/secret" element={<p>member area</p>} />
          </Route>
          <Route element={<AdminRoute />}>
            <Route path="/secret" element={<p>admin area</p>} />
          </Route>
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );

const user = { id: 1, name: "A", email: "a@x.com", role: "user" as const };

describe("route guards", () => {
  it("redirects visitors to login", () => {
    renderAt(value(null));
    expect(screen.getByText("login page")).toBeInTheDocument();
  });

  it("lets signed-in users through protected routes", () => {
    renderAt(value(user));
    expect(screen.getByText("member area")).toBeInTheDocument();
  });

  it("shows nothing while the session is loading", () => {
    renderAt(value(null, true));
    expect(screen.queryByText("login page")).not.toBeInTheDocument();
  });
});

describe("AdminRoute", () => {
  const renderAdmin = (auth: AuthValue) =>
    render(
      <AuthContext.Provider value={auth}>
        <MemoryRouter initialEntries={["/admin"]}>
          <Routes>
            <Route path="/" element={<p>home page</p>} />
            <Route path="/login" element={<p>login page</p>} />
            <Route element={<AdminRoute />}>
              <Route path="/admin" element={<p>admin area</p>} />
            </Route>
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>,
    );

  it("sends regular users home", () => {
    renderAdmin(value(user));
    expect(screen.getByText("home page")).toBeInTheDocument();
  });

  it("sends visitors to login", () => {
    renderAdmin(value(null));
    expect(screen.getByText("login page")).toBeInTheDocument();
  });

  it("admits admins", () => {
    renderAdmin(value({ ...user, role: "admin" }));
    expect(screen.getByText("admin area")).toBeInTheDocument();
  });
});
