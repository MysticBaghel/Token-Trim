"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
export default function Navigation() {
  const path = usePathname();
  return (
    <header className="mast">
      <div>
        <Link href="/" className="word">
          <svg width="31" height="31" viewBox="0 0 32 32" aria-hidden>
            <rect width="32" height="32" rx="9" fill="#08634e" />
            <path
              d="M7 8h20l-3 5H4zm3 7h12l-3 5H7zm3 7h5l-3 5h-5z"
              fill="#c0f9ad"
            />
          </svg>
          TokenTrim
        </Link>
        <nav>
          {[
            ["/", "Calculator"],
            ["/rankings", "Model rankings"],
            ["/advanced", "Advanced"],
          ].map(([url, l]) => (
            <Link
              key={url}
              aria-current={path === url ? "page" : undefined}
              href={url}
            >
              {l}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
