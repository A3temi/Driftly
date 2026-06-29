"use client";

import { DollarSign, Bot, Shield, Share2, Code, Rocket } from "lucide-react";
import FeatureCard from "./FeatureCard";

const FEATURES = [
  {
    icon: DollarSign,
    title: "Cost Savings",
    description: "Real-time pricing comparison across clouds. See exactly what you'll save before moving.",
  },
  {
    icon: Bot,
    title: "AI Autopilot",
    description: "7 specialized AI agents handle every step — from discovery to execution, autonomously.",
  },
  {
    icon: Shield,
    title: "You Control",
    description: "Human-in-the-loop checkpoints. Every critical action requires your explicit approval.",
  },
  {
    icon: Share2,
    title: "Knowledge Graph",
    description: "Neo4j-powered dependency mapping. See how your services connect before you move them.",
  },
  {
    icon: Code,
    title: "Open Source",
    description: "MIT licensed, fully transparent. Fork it, extend it, own your migration tooling.",
  },
  {
    icon: Rocket,
    title: "Production Ready",
    description: "Battle-tested patterns, rollback support, and real-time progress monitoring.",
  },
];

export default function FeaturesGrid() {
  return (
    <section id="features" className="relative px-6 py-32">
      <div className="mx-auto max-w-6xl">
        <div className="mb-16 text-center">
          <h2 className="text-3xl font-bold text-white sm:text-4xl">
            Everything you need for{" "}
            <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
              seamless migration
            </span>
          </h2>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature, i) => (
            <FeatureCard
              key={feature.title}
              icon={feature.icon}
              title={feature.title}
              description={feature.description}
              delay={i * 0.1}
            />
          ))}
        </div>
      </div>
    </section>
  );
}
