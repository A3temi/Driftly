"use client";

import { motion } from "framer-motion";
import { FolderOpen, Check } from "lucide-react";

interface Project {
  id: string;
  name: string;
  projectId: string;
  status: "active" | "inactive";
}

interface ProjectListProps {
  projects: Project[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}

export function ProjectList({ projects, selectedId, onSelect }: ProjectListProps) {
  return (
    <div className="space-y-2">
      <h3 className="text-sm font-medium text-slate-400 mb-3">
        Available Projects
      </h3>
      {projects.map((project, i) => {
        const isSelected = project.id === selectedId;

        return (
          <motion.button
            key={project.id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            type="button"
            onClick={() => onSelect(project.id)}
            className={`flex w-full items-center gap-3 rounded-lg border px-4 py-3 text-left transition-all ${
              isSelected
                ? "border-sky-500 bg-sky-500/10"
                : "border-slate-700 bg-slate-800/50 hover:border-slate-500"
            }`}
          >
            <FolderOpen
              className={`h-5 w-5 shrink-0 ${
                isSelected ? "text-sky-400" : "text-slate-500"
              }`}
            />
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium text-slate-100">
                {project.name}
              </p>
              <p className="text-xs text-slate-500">{project.projectId}</p>
            </div>
            <div className="flex items-center gap-2">
              <span
                className={`h-2 w-2 rounded-full ${
                  project.status === "active" ? "bg-emerald-500" : "bg-slate-600"
                }`}
              />
              {isSelected && <Check className="h-4 w-4 text-sky-400" />}
            </div>
          </motion.button>
        );
      })}
    </div>
  );
}
