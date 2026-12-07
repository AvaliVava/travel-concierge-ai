import type { Metadata } from "next";
import Link from "next/link";
import { ContentState } from "../../../components/content-state";

export const metadata: Metadata = { title: "Draft detail preview" };
export default function TripDetailPage() {
  return <>
    <div className="page-heading"><p className="eyebrow">The details, in one place</p><h1>Trip draft detail</h1><p>This route is a presentation shell, not a retrieved trip record.</p></div>
    <ContentState kind="unavailable" title="Draft details are unavailable">No identifier is looked up or validated here. Owned-record access and API integration belong to later checkpoints; no trip data has been loaded.</ContentState>
    <Link className="back-link" href="/trips" prefetch={false}>← Back to the draft shell</Link>
  </>;
}
