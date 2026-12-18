import { notFound } from "next/navigation";
export type Props = { params: Promise<{ id: string }> };
export async function read({ params }: Props) {
  const { id } = await params;
  if (!/^[a-zA-Z0-9_-]{24}$/.test(id)) notFound();
  const response = await fetch(
    (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000") +
      "/api/v1/reports/" +
      id,
    { cache: "no-store" },
  );
  if (response.status === 404) notFound();
  if (!response.ok) throw new Error("Report service unavailable");
  return response.json();
}
export const usd = (v: string) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(
    Number(v),
  );
