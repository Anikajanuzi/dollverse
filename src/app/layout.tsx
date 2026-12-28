import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "Dollverse", description: "Step inside the animated movie worlds of Dollverse: create a doll, dress up, and collect the memories." };
export const viewport: Viewport = { width: "device-width", initialScale: 1, viewportFit: "cover", themeColor: "#2a1548" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
