import type { MetadataRoute } from "next";
import { siteUrl } from "./site-metadata";

export default function sitemap(): MetadataRoute.Sitemap {
  return [
    { url: `${siteUrl}/` },
    { url: `${siteUrl}/certificates` },
    { url: `${siteUrl}/case-studies` },
    { url: `${siteUrl}/case-studies/aws-architecture` },
    { url: `${siteUrl}/case-studies/centralized-security-assessment` },
    { url: `${siteUrl}/case-studies/containerized-application-delivery` },
    { url: `${siteUrl}/case-studies/multi-region-aws-platform` },
    { url: `${siteUrl}/case-studies/reusable-infrastructure-automation` },
  ].map((entry) => ({
    ...entry,
    changeFrequency: "monthly" as const,
    priority: entry.url === `${siteUrl}/` ? 1 : 0.7,
  }));
}
