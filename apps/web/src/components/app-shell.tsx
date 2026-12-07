import Link from "next/link";
import type { ReactNode } from "react";

const navigation = [
  { href: "/dashboard", label: "Overview" },
  { href: "/trips", label: "Trip drafts" },
  { href: "/trips/new", label: "New draft" },
  { href: "/account", label: "Account" },
];

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <>
      <a className="skip-link" href="#main-content">Skip to content</a>
      <header className="site-header">
        <div className="header-inner">
          <Link className="brand" href="/" aria-label="Travel Concierge home">
            <span className="brand-mark" aria-hidden="true">TC</span>
            <span>Travel Concierge<span className="brand-caption">A thoughtful place to begin</span></span>
          </Link>
          <span className="phase-tag">Local preview · 3C</span>
        </div>
        <nav className="navigation" aria-label="Main navigation">
          {navigation.map(({ href, label }) => <Link key={href} href={href} prefetch={false}>{label}</Link>)}
        </nav>
      </header>
      <div className="workspace">
        <aside className="foundation-notice" aria-label="Implementation status">
          <strong>Static frontend foundation</strong>
          <span>Sign-in and live trip operations are not implemented. No account or trip data is loaded.</span>
        </aside>
        <main id="main-content" tabIndex={-1}>{children}</main>
        <footer className="site-footer">Local engineering preview. No reservations, purchases or payments can be made.</footer>
      </div>
    </>
  );
}
