"use client";

import { motion } from "framer-motion";
import { ArrowRight, Star } from "lucide-react";
import Link from "next/link";

const GITHUB_URL = "https://github.com/your-username/driftly";

export default function HeroSection() {
  return (
    <section className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden px-6 pt-20">
      {/* Background gradient orbs */}
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute left-1/4 top-1/4 h-96 w-96 rounded-full bg-blue-600/20 blur-[120px]" />
        <div className="absolute right-1/4 top-1/3 h-80 w-80 rounded-full bg-purple-600/15 blur-[100px]" />
        <div className="absolute bottom-1/4 left-1/3 h-72 w-72 rounded-full bg-cyan-500/10 blur-[80px]" />
      </div>

      <div className="relative z-10 mx-auto max-w-5xl text-center">
        {/* Badge */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="mb-8 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-2 text-xs text-slate-300 backdrop-blur-sm"
        >
          <span className="h-2 w-2 rounded-full bg-green-400 animate-pulse" />
          Built for Qwen Cloud Global AI Hackathon • Track 4: Autopilot Agent
        </motion.div>

        {/* Main heading */}
        <motion.h1
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="mb-4 text-5xl font-bold leading-tight tracking-tight text-white sm:text-6xl lg:text-7xl"
        >
          #1 Cloud Migration{" "}
          <span className="bg-gradient-to-r from-blue-400 via-cyan-400 to-blue-500 bg-clip-text text-transparent">
            Autopilot
          </span>
        </motion.h1>

        {/* Subtitle */}
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-3 text-xl text-slate-300 sm:text-2xl"
        >
          for GCP &amp; AWS → Alibaba Cloud
        </motion.p>

        {/* Tagline */}
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="mb-10 text-base text-slate-500"
        >
          AI-powered. Open source. Zero lock-in.
        </motion.p>

        {/* CTA Buttons */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center"
        >
          <a
            href={GITHUB_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-6 py-3 text-sm font-medium text-white backdrop-blur-sm transition-colors hover:bg-white/10"
          >
            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
            View on GitHub
          </a>
          <Link
            href="/onboarding"
            className="inline-flex items-center gap-2 rounded-full bg-blue-600 px-6 py-3 text-sm font-medium text-white shadow-lg shadow-blue-600/25 transition-colors hover:bg-blue-500"
          >
            Start Migration
            <ArrowRight className="h-4 w-4" />
          </Link>
        </motion.div>
      </div>

      {/* Animated cloud migration graphic — FIXED: proper sizing and centering */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.8 }}
        className="relative mt-24 flex w-full max-w-4xl items-center justify-center px-4"
        style={{ height: "200px" }}
      >
        {/* Source blocks — left side */}
        <div className="flex flex-col items-start gap-4">
          <motion.div
            className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/5 px-5 py-3.5 backdrop-blur-sm"
            animate={{ y: [0, -6, 0] }}
            transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
          >
            <div className="h-3.5 w-3.5 rounded-full bg-red-400" />
            <span className="text-base font-medium text-white">GCP</span>
          </motion.div>
          <motion.div
            className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/5 px-5 py-3.5 backdrop-blur-sm"
            animate={{ y: [0, -6, 0] }}
            transition={{ duration: 3, delay: 0.5, repeat: Infinity, ease: "easeInOut" }}
          >
            <div className="h-3.5 w-3.5 rounded-full bg-orange-400" />
            <span className="text-base font-medium text-white">AWS</span>
          </motion.div>
        </div>

        {/* Center — animated particle trail */}
        <div className="mx-8 flex items-center gap-1.5 sm:mx-16">
          {[...Array(7)].map((_, i) => (
            <motion.div
              key={i}
              className="h-2.5 w-2.5 rounded-full bg-blue-400"
              animate={{
                opacity: [0.2, 0.9, 0.2],
                scale: [0.8, 1.2, 0.8],
              }}
              transition={{
                duration: 1.5,
                delay: i * 0.18,
                repeat: Infinity,
              }}
            />
          ))}
          <ArrowRight className="ml-2 h-6 w-6 text-blue-400" />
        </div>

        {/* Target block — right side */}
        <motion.div
          className="flex items-center gap-3 rounded-xl border border-orange-500/30 bg-orange-500/10 px-6 py-4 backdrop-blur-sm"
          animate={{ y: [0, -6, 0] }}
          transition={{ duration: 3, delay: 0.3, repeat: Infinity, ease: "easeInOut" }}
        >
          <div className="h-3.5 w-3.5 rounded-full bg-orange-500" />
          <span className="text-base font-semibold text-white">Alibaba Cloud</span>
        </motion.div>
      </motion.div>

      {/* Scroll indicator */}
      <motion.div
        className="absolute bottom-8 left-1/2 -translate-x-1/2"
        animate={{ y: [0, 8, 0] }}
        transition={{ duration: 2, repeat: Infinity }}
      >
        <div className="h-10 w-6 rounded-full border-2 border-white/20 p-1">
          <motion.div
            className="h-2 w-2 rounded-full bg-white/60"
            animate={{ y: [0, 16, 0] }}
            transition={{ duration: 2, repeat: Infinity }}
          />
        </div>
      </motion.div>
    </section>
  );
}
