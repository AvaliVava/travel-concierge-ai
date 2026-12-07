import type { ReactNode } from "react";

type ContentStateProps = {
  kind: "empty" | "loading" | "unavailable";
  title: string;
  children: ReactNode;
};

export function ContentState({ kind, title, children }: ContentStateProps) {
  return (
    <section className={`content-state state-${kind}`} aria-label={title} aria-busy={kind === "loading"}>
      <span className="state-symbol" aria-hidden="true">{kind === "loading" ? "…" : "◇"}</span>
      <h2>{title}</h2>
      {kind === "loading" ? <p role="status">{children}</p> : <p>{children}</p>}
    </section>
  );
}
