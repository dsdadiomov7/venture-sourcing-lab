import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Venture Sourcing Lab",
  description: "Find early-stage companies in insurance and employee benefits. Compare the weekly rankings with my reviews and check the funding sources.",
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
