"use client"

import { useState } from "react"
import { usePathname } from "next/navigation"
import Navbar from "@/components/layout/navbar"
import Container from "@/components/layout/container"
import { useAuth } from "@/lib/auth/useAuth"
import { Eye, EyeOff } from "lucide-react"
import Link from "next/link"

function PasswordInput({
  value,
  onChange,
}: {
  value: string
  onChange: (e: React.ChangeEvent<HTMLInputElement>) => void
}) {
  const [show, setShow] = useState(false)

  return (
    <div className="relative w-full">
      <input
        type={show ? "text" : "password"}
        value={value}
        onChange={onChange}
        placeholder="Password"
        required
        className="w-full rounded-2xl border border-[var(--border)] px-5 py-4 pr-12 outline-none"
      />

      <button
        type="button"
        onClick={() => setShow(!show)}
        className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-500"
        aria-label={show ? "Hide password" : "Show password"}
      >
        {show ? <EyeOff size={18} /> : <Eye size={18} />}
      </button>
    </div>
  )
}

export default function LoginPage() {
  const { login, loading, error } = useAuth()
  const pathname = usePathname()

  const isSellerLogin = pathname === "/login/seller"
  const isBuyerLogin = pathname === "/login/buyer"

  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()

    const returnTo =
      typeof window !== "undefined"
        ? new URLSearchParams(window.location.search).get(
            "returnTo"
          ) || undefined
        : undefined

    await login(username, password, returnTo)
  }

  return (
    <main className="min-h-screen bg-[var(--background)] text-[var(--foreground)]">
      <Navbar />

      <section className="flex min-h-[80vh] items-center py-20">
        <Container>
          <div className="mx-auto max-w-md rounded-3xl border border-[var(--border)] bg-[var(--card)] p-8 shadow-sm">
            <h1 className="mb-3 text-4xl font-bold">
              {isSellerLogin
                ? "Seller Login"
                : isBuyerLogin
                  ? "Buyer Login"
                  : "Login"}
            </h1>

            <p className="mb-8 text-sm text-[var(--muted)]">
              {isSellerLogin
                ? "Sign in to manage your seller account, verification and marketplace listings."
                : isBuyerLogin
                  ? "Sign in to browse, save products, contact sellers and manage your purchases."
                  : "Sign in to your Yetesikaso account."}
            </p>

            <form
              onSubmit={handleSubmit}
              className="space-y-5"
            >
              <input
                value={username}
                onChange={(e) =>
                  setUsername(e.target.value)
                }
                placeholder="Username or email address"
                required
                className="w-full rounded-2xl border border-[var(--border)] px-5 py-4 outline-none"
              />

              <PasswordInput
                value={password}
                onChange={(e) =>
                  setPassword(e.target.value)
                }
              />

              <div className="text-right">
                <Link
                  href="/forgot-password"
                  className="text-sm font-medium text-gray-600 underline-offset-4 hover:underline"
                >
                  Forgot password?
                </Link>
              </div>

              {error && (
                <p className="text-sm text-red-500">
                  {error}
                </p>
              )}

              <button
                type="submit"
                disabled={loading}
                className="w-full rounded-2xl bg-lime-400 px-5 py-4 font-medium text-black transition hover:bg-lime-300 disabled:opacity-50"
              >
                {loading
                  ? "Logging in..."
                  : "Login"}
              </button>
            </form>
          </div>
        </Container>
      </section>
    </main>
  )
}