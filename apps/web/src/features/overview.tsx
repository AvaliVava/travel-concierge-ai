import Link from "next/link";

export function Overview() {
  return (
    <>
      <section className="hero">
        <p className="eyebrow">A little clarity, before you go</p>
        <h1>Your next chapter<br />starts with a plan.</h1>
        <p className="hero-copy">A future workspace for thoughtful travel planning. Explore the layout while secure access and connected trip drafts are still to come.</p>
        <Link className="button-link" href="/trips" prefetch={false}>Explore the draft workspace <span aria-hidden="true">↗</span></Link>
      </section>
      <section aria-labelledby="workspace-heading">
        <div className="section-heading"><p className="eyebrow">Your workspace</p><h2 id="workspace-heading">Space for the details that matter</h2></div>
        <div className="card-grid">
          <article className="feature-card"><span className="card-number" aria-hidden="true">01</span><h3>Trip drafts</h3><p>A place for future trip drafts. This preview does not retrieve or save records.</p><Link href="/trips" prefetch={false}>View the draft shell <span aria-hidden="true">→</span></Link></article>
          <article className="feature-card"><span className="card-number" aria-hidden="true">02</span><h3>Your account</h3><p>Secure identity will be introduced in a later checkpoint. No one is signed in here.</p><Link href="/account" prefetch={false}>View the account shell <span aria-hidden="true">→</span></Link></article>
        </div>
      </section>
      <section className="scope-note" aria-labelledby="scope-heading"><h2 id="scope-heading">A foundation, with clear boundaries.</h2><p>These screens establish navigation and presentation only. Authentication, owned drafts and live travel services remain unavailable.</p></section>
    </>
  );
}
