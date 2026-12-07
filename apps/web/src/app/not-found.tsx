import Link from "next/link";

export default function NotFound() {
  return <div className="page-heading"><p className="eyebrow">A different direction</p><h1>Page not found</h1><p>This page is not part of the static preview.</p><Link className="button-link" href="/">Return to the overview</Link></div>;
}
