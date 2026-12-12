export function Spinner({ large = false }: { large?: boolean }) {
  return <span className={large ? "spinner large" : "spinner"} role="status" aria-label="Loading" />;
}
