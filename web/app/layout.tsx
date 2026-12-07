import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Chicago Crime Hotspots 2019-2024",
  description:
    "Historical hotspot analysis and next-week forecasting for reported crimes in Chicago.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
