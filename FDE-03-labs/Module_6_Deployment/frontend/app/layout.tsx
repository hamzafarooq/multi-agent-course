import type { Metadata, Viewport } from "next";
import { Geist_Mono, Host_Grotesk, Instrument_Serif } from "next/font/google";
import "./globals.css";

// The deck's fonts. next/font downloads them at build time and serves them from this site:
// the browser never calls Google.
const sans = Host_Grotesk({ subsets: ["latin"], variable: "--font-host-grotesk" });
const serif = Instrument_Serif({ subsets: ["latin"], weight: "400", variable: "--font-instrument-serif" });
const mono = Geist_Mono({ subsets: ["latin"], variable: "--font-geist-mono" });

export const metadata: Metadata = {
  title: "Shop support desk",
  description: "Module 6 deployment lab: a customer support agent behind a real API.",
  robots: { index: false, follow: false },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#ffffff",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`h-full antialiased ${sans.variable} ${serif.variable} ${mono.variable}`}>
      <body className="flex min-h-full flex-col bg-page text-ink">{children}</body>
    </html>
  );
}
