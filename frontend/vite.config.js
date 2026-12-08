import { copyFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';

const base =
  process.env.VITE_BASE_PATH ||
  (process.env.GITHUB_ACTIONS === 'true' ? '/G10_paraisopolis/' : '/');

function spa404Fallback() {
  let outDir = 'dist';
  return {
    name: 'spa-404-fallback',
    configResolved(config) {
      outDir = resolve(config.root, config.build.outDir);
    },
    closeBundle() {
      const indexFile = resolve(outDir, 'index.html');
      if (existsSync(indexFile)) {
        copyFileSync(indexFile, resolve(outDir, '404.html'));
      }
    },
  };
}

export default defineConfig({
  base,
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['icon-192.svg', 'icon-512.svg', 'apple-touch-icon.svg'],
      manifest: {
        name: 'G10 Favelas — Gestão de Demandas',
        short_name: 'G10 Demandas',
        description:
          'Gestão e rastreabilidade de demandas de microempreendedores do G10 Favelas (Paraisópolis).',
        theme_color: '#0F1E36',
        background_color: '#F8FAFC',
        display: 'standalone',
        orientation: 'portrait',
        start_url: base,
        scope: base,
        lang: 'pt-BR',
        icons: [
          {
            src: `${base}icon-192.svg`,
            sizes: '192x192',
            type: 'image/svg+xml',
            purpose: 'any maskable',
          },
          {
            src: `${base}icon-512.svg`,
            sizes: '512x512',
            type: 'image/svg+xml',
            purpose: 'any maskable',
          },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,ico}'],
        navigateFallback: `${base}index.html`,
      },
    }),
    spa404Fallback(),
  ],
  server: {
    port: 5173,
    host: true,
  },
});
