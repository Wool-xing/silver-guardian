import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import PrivacyPolicy from "../pages/PrivacyPolicy";
import TermsOfService from "../pages/TermsOfService";

vi.mock("react-i18next", () => ({
  useTranslation: () => ({ t: (key: string) => key, i18n: { language: "zh-CN" } }),
}));

describe("Legal pages", () => {
  it("renders Privacy Policy", () => {
    render(<MemoryRouter><PrivacyPolicy /></MemoryRouter>);
    expect(screen.getByText("legal.privacyTitle")).toBeTruthy();
  });
  it("renders Terms of Service", () => {
    render(<MemoryRouter><TermsOfService /></MemoryRouter>);
    expect(screen.getByText("legal.termsTitle")).toBeTruthy();
  });
});
