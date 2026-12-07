import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "New draft preview" };
export default function NewTripPage() {
  return <>
    <div className="page-heading"><p className="eyebrow">Start with a simple idea</p><h1>New trip draft</h1><p>A static preview of the future draft entry screen.</p></div>
    <section className="form-preview" aria-labelledby="draft-heading">
      <h2 id="draft-heading">Give your draft a label</h2>
      <p id="draft-unavailable">Creating drafts is unavailable. Authentication and API integration are not implemented; nothing can be submitted or saved.</p>
      <fieldset disabled aria-describedby="draft-unavailable">
        <legend>Draft details preview</legend>
        <label htmlFor="draft-label">Draft label</label>
        <input id="draft-label" name="label" type="text" maxLength={120} placeholder="A label for a future draft" />
        <p className="field-hint">The existing API allows a normalized label of 1–120 characters.</p>
        <button type="button" disabled>Create draft — unavailable</button>
      </fieldset>
    </section>
    <Link className="back-link" href="/trips" prefetch={false}>← Back to the draft shell</Link>
  </>;
}
