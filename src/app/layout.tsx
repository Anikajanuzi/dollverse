import type { Metadata, Viewport } from "next";
import "@fontsource/cinzel-decorative/latin-700.css";
import "@fontsource/bungee/latin-400.css";
import "@fontsource/chewy/latin-400.css";
import "@fontsource/great-vibes/latin-400.css";
import "@fontsource/griffy/latin-400.css";
import "@fontsource/spirax/latin-400.css";
import "@fontsource/pacifico/latin-400.css";
import "@fontsource/righteous/latin-400.css";
import "@fontsource/quicksand/latin-500.css";
import "@fontsource/quicksand/latin-700.css";
import "./globals.css";

export const metadata: Metadata = { title: "Dollverse", description: "Step inside the animated movie worlds of Dollverse: create a doll, dress up, and collect the memories.", other: { "claude:search": "A browser dress-up game in the spirit of 2000s animated doll movies and fashion computer games. Create 3D dolls, change hair, face and make-up, try on and recolour clothes, pose, take photos and explore six themed worlds." } };
export const viewport: Viewport = { width: "device-width", initialScale: 1, viewportFit: "cover", themeColor: "#2a1548" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
