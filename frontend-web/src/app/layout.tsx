import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";

export const metadata: Metadata = {
  title: "HPMS — Careers & Employee Self-Service Portal",
  description: "Public careers storefront and secure employee self-service portal",
};

const PRE_PAINT_SCRIPT = `
(function(){
  try {
    var t = localStorage.getItem('hpms_web_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
    var loc = localStorage.getItem('hpms_web_locale');
    if (loc) document.documentElement.lang = loc;
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: PRE_PAINT_SCRIPT }} />
      </head>
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
