"use client";

import LandingNav from "@/components/landing/LandingNav";
import HeroSection from "@/components/landing/HeroSection";
import WorkflowSteps from "@/components/landing/WorkflowSteps";
import FeaturesGrid from "@/components/landing/FeaturesGrid";
import AgentArchitecture from "@/components/landing/AgentArchitecture";
import FlowDiagram from "@/components/landing/FlowDiagram";
import TechStackBar from "@/components/landing/TechStackBar";
import HackathonBadge from "@/components/landing/HackathonBadge";
import CTASection from "@/components/landing/CTASection";
import Footer from "@/components/landing/Footer";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-white antialiased">
      {/* Sticky navigation */}
      <LandingNav />

      {/* Hero */}
      <HeroSection />

      {/* Divider */}
      <div className="mx-auto h-px w-full max-w-6xl bg-gradient-to-r from-transparent via-white/10 to-transparent" />

      {/* 4-Step Workflow */}
      <WorkflowSteps />

      {/* Divider */}
      <div className="mx-auto h-px w-full max-w-6xl bg-gradient-to-r from-transparent via-white/10 to-transparent" />

      {/* Features Grid */}
      <FeaturesGrid />

      {/* Divider */}
      <div className="mx-auto h-px w-full max-w-6xl bg-gradient-to-r from-transparent via-white/10 to-transparent" />

      {/* Agent Architecture */}
      <AgentArchitecture />

      {/* Divider */}
      <div className="mx-auto h-px w-full max-w-6xl bg-gradient-to-r from-transparent via-white/10 to-transparent" />

      {/* Flow Diagram */}
      <FlowDiagram />

      {/* Tech Stack */}
      <TechStackBar />

      {/* Divider */}
      <div className="mx-auto h-px w-full max-w-6xl bg-gradient-to-r from-transparent via-white/10 to-transparent" />

      {/* Hackathon Badge */}
      <HackathonBadge />

      {/* CTA Section */}
      <CTASection />

      {/* Footer */}
      <Footer />
    </div>
  );
}
