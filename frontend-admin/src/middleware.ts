import { NextRequest, NextResponse } from "next/server";

const LOCALES = new Set(["en", "km", "zh"]);

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const seg = pathname.split("/")[1];
  if (LOCALES.has(seg)) {
    const rest = pathname.slice(seg.length + 1) || "/";
    const url = request.nextUrl.clone();
    url.pathname = rest;
    const res = NextResponse.rewrite(url);
    res.cookies.set("hpms_admin_locale", seg, { path: "/" });
    return res;
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next|favicon.ico).*)"],
};
