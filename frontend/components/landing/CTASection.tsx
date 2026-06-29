"use client";

import { motion } from "framer-motion";
import { ArrowRight, Star } from "lucide-react";
import Link from "next/link";

const GITHUB_URL = "https://github.com/your-username/driftly";

export default function CTASection() {
  return (
    <section className="relative px-6 py-32">
      {/* Background gradient */}
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute bottom-0 left-1/2 h-80 w-[600px] -translate-x-1/2 rounded-full bg-blue-600/10 blur-[120px]" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
        className="relative mx-auto max-w-3xl text-center"
      >
        <h2 className="mb-6 text-3xl font-bold text-white sm:text-4xl lg:text-5xl">
          Ready to save on{" "}
          <span className="bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
            cloud costs?
          </span>
        </h2>

        <div className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
          <a
            href={GITHUB_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-full border border-yellow-500/30 bg-yellow-500/10 px-6 py-3 text-sm font-medium text-yellow-300 transition-colors hover:bg-yellow-500/20"
          >
            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
            Star on GitHub
          </a>
          <Link
            href="/onboarding"
            className="inline-flex items-center gap-2 rounded-full bg-blue-600 px-6 py-3 text-sm font-medium text-white shadow-lg shadow-blue-600/25 transition-colors hover:bg-blue-500"
          >
            Start Migration
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </motion.div>
    </section>
  );
}
