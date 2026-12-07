import Link from "next/link";
import type { Metadata } from "next";
import { ContentState } from "../../components/content-state";

export const metadata: Metadata = { title: "Trip drafts" };
export default function TripsPage() {
  return <>
    <div className="page-heading"><p className="eyebrow">Room for a new idea</p><h1>Trip drafts</h1><p>Your future drafts workspace. This screen does not query stored records.</p></div>
    <ContentState kind="empty" title="Trip drafts are not connected">Once secure access and API integration are implemented, permitted drafts can appear here. This is a layout preview, not a report that your database is empty.</ContentState>
    <div className="page-actions"><Link className="button-link" href="/trips/new" prefetch={false}>Preview the creation screen</Link><Link href="/trips/preview" prefetch={false}>Preview the detail screen</Link></div>
  </>;
}
