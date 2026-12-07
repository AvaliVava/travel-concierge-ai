import type { Metadata } from "next";
import { ContentState } from "../../components/content-state";

export const metadata: Metadata = { title: "Account preview" };
export default function AccountPage() {
  return <>
    <div className="page-heading"><p className="eyebrow">A place of your own</p><h1>Your account</h1><p>Account presentation only. There is no authenticated user in this preview.</p></div>
    <ContentState kind="unavailable" title="Sign-in is not implemented">Identity verification, sessions and account information are deferred. This page does not contact an identity provider or create an account.</ContentState>
  </>;
}
