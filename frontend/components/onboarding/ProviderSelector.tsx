"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Cloud, Server } from "lucide-react";
import type { CloudProvider } from "@/lib/types";

interface ProviderSelectorProps {
  selected: CloudProvider | null;
  onSelect: (provider: CloudProvider) => void;
}

const providers = [
  {
    id: "gcp" as CloudProvider,
    name: "Google Cloud Platform",
    shortName: "GCP",
    icon: Cloud,
    color: "from-blue-500 to-blue-600",
    borderColor: "border-blue-500",
    description: "Compute Engine, Cloud SQL, GKE, Cloud Storage",
  },
  {
    id: "aws" as CloudProvider,
    name: "Amazon Web Services",
    shortName: "AWS",
    icon: Server,
    color: "from-amber-500 to-orange-600",
    borderColor: "border-amber-500",
    description: "EC2, RDS, EKS, S3, Lambda",
  },
];

export function ProviderSelector({ selected, onSelect }: ProviderSelectorProps) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
      {providers.map((provider) => {
        const isSelected = selected === provider.id;
        const Icon = provider.icon;

        return (
          <motion.button
            key={provider.id}
            type="button"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => onSelect(provider.id)}
            className={`relative flex flex-col items-center gap-4 rounded-xl border-2 p-8 text-center transition-all ${
              isSelected
                ? `${provider.borderColor} bg-slate-800/80 shadow-lg`
                : "border-slate-700 bg-slate-800/50 hover:border-slate-500 hover:bg-slate-800/70"
            }`}
          >
            {/* Selection indicator */}
            {isSelected && (
              <motion.div
                layoutId="provider-indicator"
                className="absolute top-3 right-3 h-3 w-3 rounded-full bg-emerald-500"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
              />
            )}

            {/* Icon */}
            <div
              className={`flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br ${provider.color}`}
            >
              <Icon className="h-8 w-8 text-white" />
            </div>

            {/* Labels */}
            <div>
              <h3 className="text-lg font-semibold text-slate-100">
                {provider.shortName}
              </h3>
              <p className="mt-1 text-sm text-slate-400">{provider.name}</p>
            </div>

            {/* Description */}
            <p className="text-xs text-slate-500">{provider.description}</p>
          </motion.button>
        );
      })}
    </div>
  );
}
