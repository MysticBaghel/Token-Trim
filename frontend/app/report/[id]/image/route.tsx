import { ImageResponse } from "next/og";
import { read, usd, type Props } from "../data";
export async function GET(_: Request, p: Props) {
  const r = await read(p);
  return new ImageResponse(
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 88,
        background: "#e3f6ec",
        color: "#173d33",
        width: "100%",
        height: "100%",
        fontSize: 46,
      }}
    >
      TokenTrim / Estimated monthly savings
      <strong style={{ fontSize: 66, marginTop: 48, marginBottom: 48 }}>
        {usd(r.monthly_savings)}
      </strong>
      {usd(r.annual_savings)} per year
    </div>,
    { width: 1200, height: 630 },
  );
}
