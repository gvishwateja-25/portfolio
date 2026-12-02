import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getMeta, manifest } from "../_content";
import { CaseStudyBody, caseStudyMetadata } from "../_render";

export const dynamicParams = false;

export function generateStaticParams() {
  return manifest.filter((m) => m.slug !== "index").map((m) => ({ slug: m.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const meta = getMeta(slug);
  if (!meta || slug === "index") return {};
  return caseStudyMetadata(meta, `/case-studies/${slug}`);
}

export default async function CaseStudyPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  if (slug === "index" || !getMeta(slug)) notFound();
  return <CaseStudyBody slug={slug} />;
}
