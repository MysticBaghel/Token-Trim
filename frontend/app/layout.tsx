import "./style.css";
import "./desk.css";
import "./share.css";
import type { ReactNode } from "react";
import localFont from "next/font/local";
import Navigation from "./navigation";
const geist = localFont({
  src: "../node_modules/next/dist/next-devtools/server/font/geist-latin.woff2",
  variable: "--geist",
  weight: "100 900",
});
export const metadata = {
  title: "TokenTrim | Model cost calculator",
  description: "Compare monthly API costs for your workload.",
};
export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={geist.variable}>
      <body>
        <Navigation />
        {children}
      </body>
    </html>
  );
}
