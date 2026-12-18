"use client";
export default function ErrorState({ reset }: { reset: () => void }) {
  return (
    <main className="snapshot">
      <h1>Couldn’t load this report</h1>
      <p>The report service may be temporarily unavailable.</p>
      <button onClick={reset}>Try again</button>
    </main>
  );
}
