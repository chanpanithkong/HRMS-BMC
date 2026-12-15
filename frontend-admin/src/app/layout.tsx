import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";

export const metadata: Metadata = {
  title: "HPMS Admin Console — Enterprise HR & Payroll Management",
  description: "Cambodia Enterprise HR & Payroll Administration Console",
};

const PRE_PAINT_SCRIPT = `
(function(){
  try {
    var t = localStorage.getItem('hpms_admin_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
    var a = localStorage.getItem('hpms_admin_accent');
    if (a) document.documentElement.setAttribute('data-accent', a);
    var fs = localStorage.getItem('hpms_admin_font_size');
    var map = { sm: '15.5px', md: '17.5px', lg: '19px', xl: '20.5px' };
    if (fs && map[fs]) document.documentElement.style.setProperty('--root-font-size', map[fs]);
    var loc = localStorage.getItem('hpms_admin_locale');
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
