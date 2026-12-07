import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { AppShell } from "../src/components/app-shell";
import { ContentState } from "../src/components/content-state";
import HomePage from "../src/app/page";
import DashboardPage from "../src/app/dashboard/page";
import TripsPage from "../src/app/trips/page";
import NewTripPage from "../src/app/trips/new/page";
import TripDetailPage from "../src/app/trips/[tripId]/page";
import TripsLoading from "../src/app/trips/loading";
import AccountPage from "../src/app/account/page";
import NotFound from "../src/app/not-found";

describe("static customer foundation", () => {
  it("provides semantic landmarks and internal workspace navigation", () => {
    render(<AppShell><HomePage /></AppShell>);
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("main")).toHaveAttribute("id", "main-content");
    expect(screen.getByRole("contentinfo")).toHaveTextContent("No reservations, purchases or payments");
    const navigation = screen.getByRole("navigation", { name: "Main navigation" });
    expect(within(navigation).getAllByRole("link").map((link) => link.getAttribute("href"))).toEqual(["/dashboard", "/trips", "/trips/new", "/account"]);
    expect(screen.getByRole("complementary", { name: "Implementation status" })).toHaveTextContent("Sign-in and live trip operations are not implemented");
  });

  it("offers a keyboard skip link followed by keyboard-accessible navigation", async () => {
    const user = userEvent.setup();
    render(<AppShell><HomePage /></AppShell>);
    await user.tab();
    expect(screen.getByRole("link", { name: "Skip to content" })).toHaveFocus();
    expect(screen.getByRole("link", { name: "Skip to content" })).toHaveAttribute("href", "#main-content");
    await user.tab();
    expect(screen.getByRole("link", { name: "Travel Concierge home" })).toHaveFocus();
    await user.tab();
    expect(screen.getByRole("link", { name: "Overview" })).toHaveFocus();
  });

  it.each([
    ["home", HomePage], ["dashboard", DashboardPage], ["trips", TripsPage],
    ["new draft", NewTripPage], ["detail", TripDetailPage], ["account", AccountPage],
  ] as const)("renders the %s shell without identity or live data", (_, Page) => {
    render(<AppShell><Page /></AppShell>);
    expect(within(screen.getByRole("main")).getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(screen.getByRole("complementary")).toHaveTextContent("No account or trip data is loaded");
    expect(fetch).not.toHaveBeenCalled();
    expect(screen.queryByRole("button", { name: /sign in|log in|register/i })).not.toBeInTheDocument();
  });

  it("never presents an unqueried database as empty", () => {
    render(<TripsPage />);
    expect(screen.getByText(/not a report that your database is empty/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Preview the detail screen" })).toHaveAttribute("href", "/trips/preview");
  });

  it("labels and disables draft entry without a submission mechanism", async () => {
    render(<NewTripPage />);
    const input = screen.getByRole("textbox", { name: "Draft label" });
    expect(input).toBeDisabled();
    expect(input).toHaveAttribute("maxLength", "120");
    const button = screen.getByRole("button", { name: /Create draft/ });
    expect(button).toBeDisabled();
    expect(button).toHaveAttribute("type", "button");
    expect(document.querySelector("form")).toBeNull();
    await userEvent.setup().click(button);
    expect(fetch).not.toHaveBeenCalled();
  });

  it("does not imply a supplied detail identifier was retrieved or validated", () => {
    render(<TripDetailPage />);
    expect(screen.getByText(/No identifier is looked up or validated/)).toBeInTheDocument();
  });

  it("exposes a loading status for the interface only", () => {
    render(<TripsLoading />);
    expect(screen.getByRole("status")).toHaveTextContent("not database records");
    expect(screen.getByRole("region")).toHaveAttribute("aria-busy", "true");
  });

  it.each(["empty", "unavailable"] as const)("does not mark the %s presentation as busy or successful", (kind) => {
    render(<ContentState kind={kind} title="Unavailable feature">No live integration.</ContentState>);
    expect(screen.getByRole("region")).toHaveAttribute("aria-busy", "false");
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
  });

  it("provides a usable unknown-page recovery link", () => {
    render(<NotFound />);
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Page not found");
    expect(screen.getByRole("link")).toHaveAttribute("href", "/");
  });

  it("fails explicitly if a component attempts a network request", async () => {
    await expect(fetch("https://example.invalid")).rejects.toThrow("Offline component test attempted network");
  });
});
