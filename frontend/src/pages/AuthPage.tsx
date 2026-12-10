import { useState, type FormEvent } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const field = "mt-1 w-full rounded-xl border-2 border-line bg-white px-3 py-2.5 outline-none focus:border-brand";

export default function AuthPage({ mode }: { mode: "login" | "register" }) {
  const { user, login, register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const isLogin = mode === "login";

  if (user) return <Navigate to="/" replace />;

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      if (isLogin) await login(email, password);
      else await register(name, email, password);
      navigate((location.state as { from?: string } | null)?.from ?? "/", { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="mx-auto grid min-h-[calc(100vh-4rem)] max-w-5xl items-center gap-10 px-4 py-10 md:grid-cols-2">
      <div>
        <h1 className="text-4xl font-extrabold leading-tight sm:text-5xl">
          {isLogin ? "Welcome back." : "Your seat is waiting."}
        </h1>
        <p className="mt-4 max-w-sm text-lg text-ink-soft">
          {isLogin ? "Log in to see your tickets and find what's on next." : "Create an account to book concerts, matches, talks and plays."}
        </p>
      </div>

      <form onSubmit={submit} className="rounded-2xl bg-stock p-6 shadow-[0_1px_0_var(--color-line)] sm:p-8" noValidate>
        <h2 className="text-2xl font-bold">{isLogin ? "Log in" : "Create account"}</h2>
        {!isLogin && (
          <label className="mt-5 block text-sm font-semibold">
            Name
            <input className={field} value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" required />
          </label>
        )}
        <label className="mt-5 block text-sm font-semibold">
          Email
          <input className={field} type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required />
        </label>
        <label className="mt-5 block text-sm font-semibold">
          Password
          <input
            className={field}
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={isLogin ? "current-password" : "new-password"}
            minLength={8}
            required
          />
          {!isLogin && <span className="mt-1 block text-xs font-normal text-ink-soft">At least 8 characters.</span>}
        </label>
        {error && <p role="alert" className="mt-4 rounded-lg bg-danger/10 px-3 py-2 text-sm font-semibold text-danger">{error}</p>}
        <button disabled={busy} className="mt-6 w-full rounded-xl bg-brand py-3 font-bold text-white hover:bg-brand-deep disabled:opacity-60">
          {busy ? "Please wait…" : isLogin ? "Log in" : "Sign up"}
        </button>
        <p className="mt-4 text-center text-sm text-ink-soft">
          {isLogin ? "New here? " : "Already have an account? "}
          <Link to={isLogin ? "/register" : "/login"} className="font-bold text-brand underline">
            {isLogin ? "Create an account" : "Log in"}
          </Link>
        </p>
      </form>
    </main>
  );
}
