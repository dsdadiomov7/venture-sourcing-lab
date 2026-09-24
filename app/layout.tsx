import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Venture Sourcing Lab",
  description: "Create a thesis-led sourcing brief and request a ranked shortlist of venture opportunities.",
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
