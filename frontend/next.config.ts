import type { NextConfig } from "next";

const config: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  // Las reglas para agentes están en el AGENTS.md de la raíz.
  agentRules: false,
};

export default config;
