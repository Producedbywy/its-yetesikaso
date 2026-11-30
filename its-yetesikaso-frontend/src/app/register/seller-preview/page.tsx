import Link from "next/link"
import { ArrowRight, Building2, UserRound } from "lucide-react"

import Navbar from "@/components/layout/navbar"
import Footer from "@/components/layout/footer"
import Container from "@/components/layout/container"

const sellerOptions = [
  {
    title: "Individual Seller",
    description:
      "Sell your own products or services as an individual. Verify your identity using your Ghana Card before publishing listings.",
    icon: UserRound,
    href: "/register/seller/individual",
    action: "Register as an Individual",
  },
  {
    title: "Company Seller",
    description:
      "Register a business seller account. Provide your company information and verify the identity of an authorised representative.",
    icon: Building2,
    href: "/register/seller/company",
    action: "Register as a Company",
  },
]

export default function SellerRegistrationSelectionPage() {
  return (
    <main className="min-h-screen bg-[var(--background)] text-[var(--foreground)]">
      <Navbar />

      <section className="px-4 py-14 sm:py-20">
        <Container>
          <div className="mx-auto max-w-4xl">
            <div className="mb-12 text-center">
              <p className="mb-3 text-xs font-bold uppercase tracking-[0.2em] text-lime-700">
                Sell on Yetesikaso
              </p>

              <h1 className="text-3xl font-bold tracking-tight sm:text-5xl">
                How would you like to sell?
              </h1>

              <p className="mx-auto mt-5 max-w-2xl text-base leading-7 text-[var(--muted)]">
                Choose the account that best describes how
                you plan to sell on Yetesikaso.
                Both account types require identity
                verification before publishing listings.
              </p>
            </div>

            <div className="grid gap-6 md:grid-cols-2">
              {sellerOptions.map((option) => {
                const Icon = option.icon

                return (
                  <div
                    key={option.href}
                    className="flex flex-col rounded-3xl border border-[var(--border)] bg-[var(--card)] p-7 shadow-sm transition hover:border-lime-400 sm:p-9"
                  >
                    <div className="mb-7 flex h-16 w-16 items-center justify-center rounded-2xl bg-lime-100 text-lime-800">
                      <Icon size={30} />
                    </div>

                    <h2 className="text-2xl font-bold">
                      {option.title}
                    </h2>

                    <p className="mt-4 flex-1 text-sm leading-7 text-[var(--muted)]">
                      {option.description}
                    </p>

                    <Link
                      href={option.href}
                      className="mt-9 inline-flex items-center justify-between gap-3 rounded-xl bg-[var(--primary)] px-5 py-4 font-semibold text-gray-950 transition hover:brightness-95"
                    >
                      {option.action}
                      <ArrowRight size={19} />
                    </Link>
                  </div>
                )
              })}
            </div>

            <div className="mt-10 rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 text-center">
              <p className="font-semibold">
                Already have a Yetesikaso account?
              </p>

              <p className="mt-2 text-sm text-[var(--muted)]">
                You don't need to register again.
                Sign in to apply for seller access.
              </p>

              <Link
                href="/login/seller?returnTo=%2Fseller%2Fonboarding"
                className="mt-4 inline-flex items-center gap-2 font-semibold text-[var(--foreground)] underline underline-offset-4"
              >
                Log in and continue
                <ArrowRight size={17} />
              </Link>
            </div>

            <div className="mt-8 text-center">
              <Link
                href="/become-a-seller"
                className="text-sm font-medium text-[var(--muted)] underline underline-offset-4"
              >
                Back to Become a Seller
              </Link>
            </div>
          </div>
        </Container>
      </section>

      <Footer />
    </main>
  )
}
