import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Venture Sourcing Lab",
  description: "Discover venture funding announcements and early-stage companies, explore founders and investors, and save a sourcing brief.",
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
