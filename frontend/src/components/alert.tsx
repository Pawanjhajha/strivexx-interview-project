interface AlertProps {
  variant: "error" | "success" | "warning";
  children: React.ReactNode;
}

export function Alert({ variant, children }: AlertProps) {
  return (
    <div className={`alert ${variant}`} role={variant === "error" ? "alert" : "status"}>
      {children}
    </div>
  );
}
