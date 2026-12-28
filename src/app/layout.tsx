import type { Metadata, Viewport } from "next";
import "@fontsource/cinzel-decorative/700.css";
import "@fontsource/bungee/400.css";
import "@fontsource/chewy/400.css";
import "@fontsource/great-vibes/400.css";
import "@fontsource/quicksand/500.css";
import "@fontsource/quicksand/700.css";
import "./globals.css";

export const metadata: Metadata = { title: "Dollverse", description: "Step inside the animated movie worlds of Dollverse: create a doll, dress up, and collect the memories." };
export const viewport: Viewport = { width: "device-width", initialScale: 1, viewportFit: "cover", themeColor: "#2a1548" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
