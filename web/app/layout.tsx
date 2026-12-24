import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ChaosTwin — AI Traffic Digital Twin & Signal Optimization",
  description: "Turn plain traffic video of messy junctions into a calibrated digital twin, then let AI find a better signal plan.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-bg0 text-text-hi antialiased">
        {children}
      </body>
    </html>
  );
}
