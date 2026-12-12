import { AppHeader } from "@/components/app-header";
import { AuthGate } from "@/components/auth-gate";
import { VerifyEmailBanner } from "@/components/verify-email-banner";

export default function ProtectedLayout({ children }: { children: React.ReactNode }) {
  return (
    <AuthGate>
      <AppHeader />
      <main className="page">
        <VerifyEmailBanner />
        {children}
      </main>
    </AuthGate>
  );
}
