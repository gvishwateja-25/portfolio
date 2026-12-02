import type { Metadata } from "next";
import { getMeta } from "./_content";
import { CaseStudyBody, caseStudyMetadata } from "./_render";

export function generateMetadata(): Metadata {
  return caseStudyMetadata(getMeta("index")!, "/case-studies");
}

export default function CaseStudiesIndex() {
  return <CaseStudyBody slug="index" />;
}
