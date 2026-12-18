"use client";
export function PrintReport() {
  return <button onClick={() => window.print()}>Print / Save PDF</button>;
}
