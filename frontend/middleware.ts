// middleware.ts
// Next.js middleware for authentication

import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export function middleware(request: NextRequest) {
  // This is a client-side only app with sessionStorage authentication
  // Middleware cannot access sessionStorage, so route protection happens in components
  return NextResponse.next();
}

export const config = {
  matcher: ["/dashboard/:path*"],
};
