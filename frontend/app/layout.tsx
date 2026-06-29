import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Providers } from "./providers";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Driftly - Cloud Migration Autopilot",
  description:
    "Automate cloud infrastructure migration from GCP or AWS to Alibaba Cloud with AI-powered orchestration.",
  keywords: [
    "cloud migration",
    "alibaba cloud",
    "gcp",
    "aws",
    "autopilot",
    "ai agent",
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className={inter.className}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
