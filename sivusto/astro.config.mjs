import { defineConfig } from "astro/config";

// Sivusto on kokonaan staattinen (päätösloki P26, P46). Tuloste on hakemistossa dist/
// ja sen voi siirtää mille tahansa isännöitsijälle.
export default defineConfig({
  site: "https://randokone.fi",
  output: "static",
  trailingSlash: "always",
  build: { format: "directory", inlineStylesheets: "never" },
  devToolbar: { enabled: false },
});
