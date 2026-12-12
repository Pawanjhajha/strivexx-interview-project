import { Spinner } from "./spinner";

interface SubmitButtonProps {
  loading: boolean;
  children: React.ReactNode;
  loadingLabel?: string;
}

export function SubmitButton({ loading, children, loadingLabel = "Please wait…" }: SubmitButtonProps) {
  return (
    <button type="submit" className="button" disabled={loading}>
      {loading ? (
        <>
          <Spinner /> {loadingLabel}
        </>
      ) : (
        children
      )}
    </button>
  );
}
