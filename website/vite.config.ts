import { defineConfig, type Plugin } from "vite";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

// Claim sentences are written into the page at build time from claims.json, so the page and the ledger cannot drift.
function claimSentences(): Plugin {
  const dataPath = fileURLToPath(new URL("./public/data.json", import.meta.url));
  const dataDigest = createHash("sha256").update(readFileSync(dataPath)).digest("hex");
  const path = fileURLToPath(new URL("../claims.json", import.meta.url));
  const claims = JSON.parse(readFileSync(path, "utf8")).claims as { id: string; text: string }[];
  const byId = new Map(claims.map((c) => [c.id, c.text]));
  const escape = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  // Exponents such as 1e-5 and the terms DP-SGD, CIFAR-10 and f-DP stay on one line. The text is unchanged,
  // so check_projection.py compares each claim sentence with its tags removed.
  const keepWhole = (s: string) => s.replace(/\d+(?:\.\d+)?e-\d+|\bDP-SGD\b|\bCIFAR-10\b|\bf-DP\b/g, (m) => `<span class="nb">${m}</span>`);
  return {
    name: "claim-sentences",
    transformIndexHtml(html) {
      return html.replace("<!--study-data-digest-->", `<meta name="study-data-sha256" content="${dataDigest}">`).replace(/<!--claim:(C\d+)-->/g, (_m, id: string) => {
        const text = byId.get(id);
        if (text === undefined) throw new Error(`claim ${id} is not in claims.json`);
        return escape(text);
      }).replace(/>([^<]+)</g, (_m, text: string) => `>${keepWhole(text)}<`);
    },
  };
}

// SITE_BASE is the path served by the host.
export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimSentences()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
