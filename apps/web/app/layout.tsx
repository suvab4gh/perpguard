import type { Metadata } from "next";
import { SolanaProvider } from "@/components/solana-provider";
import "./globals.css";

export const metadata: Metadata = {
  title: "PerpGuard Dashboard",
  description: "Auto-hedging vault telemetry and controls",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <SolanaProvider>{children}</SolanaProvider>
      </body>
    </html>
  );
}
