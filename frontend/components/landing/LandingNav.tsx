"use client";

import { motion, useScroll, useTransform } from "framer-motion";
import { ArrowRight } from "lucide-react";
import Link from "next/link";
import GitHubButton from "./GitHubButton";

const NAV_LINKS = [
  { label: "Features", href: "#features" },
  { label: "How It Works", href: "#workflow" },
  { label: "Agents", href: "#agents" },
];

export default function LandingNav() {
  const { scrollY } = useScroll();
  const bgOpacity = useTransform(scrollY, [0, 100], [0, 0.8]);
  const borderOpacity = useTransform(scrollY, [0, 100], [0, 0.1]);

  return (
    <motion.nav
      className="fixed top-0 z-50 w-full"
      style={{
        backgroundColor: `rgba(2, 6, 23, ${bgOpacity.get()})`,
      }}
    >
      <motion.div
        className="absolute inset-0 border-b backdrop-blur-xl"
        style={{
          borderColor: `rgba(255, 255, 255, ${borderOpacity.get()})`,
          backgroundColor: `rgba(2, 6, 23, 0.6)`,
        }}
      />
      <div className="relative mx-auto flex max-w-7xl items-center px-6 py-4">
        {/* Logo — left */}
        <Link href="/" className="text-xl font-bold text-white">
          Driftly
        </Link>

        {/* Center links — absolute center, smooth scroll */}
        <div className="absolute left-1/2 top-1/2 hidden -translate-x-1/2 -translate-y-1/2 items-center gap-8 md:flex">
          {NAV_LINKS.map((link) => (
            <a
              key={link.href}
              href={link.href}
              onClick={(e) => {
                e.preventDefault();
                const target = document.querySelector(link.href);
                if (target) {
                  target.scrollIntoView({ behavior: "smooth", block: "start" });
                }
              }}
              className="text-sm text-slate-400 transition-colors hover:text-white"
            >
              {link.label}
            </a>
          ))}
        </div>

        {/* Right actions — pushed to end */}
        <div className="ml-auto flex items-center gap-3">
          <GitHubButton className="hidden sm:inline-flex" />
          <Link
            href="/onboarding"
            className="inline-flex items-center gap-2 rounded-full bg-blue-600 px-5 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-500"
          >
            Start Migration
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    </motion.nav>
  );
}
