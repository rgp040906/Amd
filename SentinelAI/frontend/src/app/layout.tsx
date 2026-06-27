import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/layout/Sidebar";
import Providers from "@/components/providers/Providers";

export const metadata: Metadata = {
  title: "SentinelAI — AI-Powered Cybersecurity Platform",
  description: "Detect threats, map to MITRE ATT&CK, assess severity, and generate incident response plans with AI-powered log analysis.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body suppressHydrationWarning>
        <Providers>
          <Sidebar />
          <main className="main-content">{children}</main>
        </Providers>
      </body>
    </html>
  );
}

