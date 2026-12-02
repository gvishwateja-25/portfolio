import type { Metadata } from "next";
import { getFragment, type CaseStudyMeta } from "./_content";

export function caseStudyMetadata(m: CaseStudyMeta, urlPath: string): Metadata {
  return {
    title: m.title,
    description: m.description,
    alternates: { canonical: urlPath },
    openGraph: {
      type: "website",
      url: urlPath,
      siteName: "Vishwateja Gorumanthula",
      title: m.title,
      description: m.description,
      images: [{ url: "/images/og.png", width: 1200, height: 630, alt: m.title }],
    },
    twitter: { card: "summary_large_image", title: m.title, description: m.description, images: ["/images/og.png"] },
  };
}

export function CaseStudyBody({ slug }: { slug: string }) {
  return (
    <div className="cs">
      <main className="wrap" dangerouslySetInnerHTML={{ __html: getFragment(slug) }} />
    </div>
  );
}
