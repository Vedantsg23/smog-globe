import "@fontsource-variable/anek-latin/standard.css";
import "./globals.css";
import type { Metadata, Viewport } from "next";

const title = "Smog Globe: tomorrow's air in India's cities";
const description = "A 3D snow globe filled with the air your city is forecast to breathe. Predicts the official AQI of 40 Indian cities for the next three days.";

export const metadata: Metadata = {
  metadataBase: new URL("https://smog-globe.vercel.app"),
  title,
  description,
  openGraph: { title, description, type: "website", images: [{ url: "/og.jpg", width: 1200, height: 630, alt: "A snow globe of Delhi filled with brown smog" }] },
  twitter: { card: "summary_large_image", title, description, images: ["/og.jpg"] },
};
export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: "#b68f60" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-IN">
      <body>{children}</body>
    </html>
  );
}
