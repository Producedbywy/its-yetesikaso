"use client"

import { useEffect, useState } from "react"
import Link from "next/link"

import Navbar from "@/components/layout/navbar"
import Footer from "@/components/layout/footer"
import Container from "@/components/layout/container"

import SellerApplicationForm from "@/components/seller/seller-application-form"

import {
  getMyProfile,
  type SellerProfile,
} from "@/lib/api/seller"

import { getAccessToken } from "@/lib/auth/tokens"

const loginUrl =
  "/login/seller?returnTo=%2Fseller%2Fonboarding"

export default function SellerOnboardingPage() {
  const [profile, setProfile] =
    useState<SellerProfile | null>(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const [authenticated, setAuthenticated] = useState(false)

  useEffect(() => {
    let cancelled = false

    async function loadProfile() {
      if (!getAccessToken()) {
        if (!cancelled) {
          setAuthenticated(false)
          setLoading(false)
        }
        return
      }

      try {
        const data = await getMyProfile()

        if (cancelled) return

        setAuthenticated(true)
        setProfile(data)
      } catch (err: unknown) {
        if (cancelled) return

        setError(
          err instanceof Error
            ? err.message
            : "Unable to load your account."
        )
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    void loadProfile()

    return () => {
      cancelled = true
    }
  }, [])

  const canApply =
    profile?.role === "user" ||
    (
      profile?.role === "seller" &&
      profile.verification_status === "rejected"
    )

  const isPending =
    profile?.role === "seller" &&
    profile.verification_status === "pending"

  const isApproved =
    profile?.role === "seller" &&
    profile.verification_status === "verified"

  return (
    <main className="min-h-screen bg-[var(--background)] text-[var(--foreground)]">
      <Navbar />

      <section className="px-4 py-12 sm:py-16">
        <Container>
          <div className="mx-auto max-w-3xl">

            <div className="mb-9 text-center">
              <p className="mb-3 text-xs font-bold uppercase tracking-[0.2em] text-lime-700">
                Yetesikaso Marketplace
              </p>

              <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
                Become a Seller
              </h1>

              <p className="mx-auto mt-4 max-w-xl leading-7 text-[var(--muted)]">
                Complete your seller application and
                identity verification to start selling
                on Yetesikaso.
              </p>
            </div>

            {loading && (
              <div className="rounded-3xl border border-[var(--border)] bg-[var(--card)] p-10 text-center">
                <p className="text-[var(--muted)]">
                  Loading your account...
                </p>
              </div>
            )}

            {!loading && !authenticated && !error && (
              <div className="rounded-3xl border border-[var(--border)] bg-[var(--card)] p-8 text-center sm:p-12">
                <h2 className="text-2xl font-bold">
                  Sign in to continue
                </h2>

                <p className="mt-4 leading-7 text-[var(--muted)]">
                  You need a verified Yetesikaso
                  account before submitting your
                  seller application.
                </p>

                <Link
                  href={loginUrl}
                  className="mt-7 inline-flex rounded-xl bg-lime-400 px-7 py-4 font-semibold text-black hover:bg-lime-300"
                >
                  Log In to Continue
                </Link>
              </div>
            )}

            {!loading && error && (
              <div className="rounded-2xl border border-red-200 bg-red-50 p-6">
                <p role="alert" className="text-sm text-red-700">
                  {error}
                </p>

                <Link
                  href={loginUrl}
                  className="mt-4 inline-block text-sm font-semibold text-red-800 underline"
                >
                  Sign in again
                </Link>
              </div>
            )}

            {!loading && profile && canApply && (
              <div className="rounded-3xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-sm sm:p-10">

                {profile.verification_status === "rejected" && (
                  <div className="mb-7 rounded-xl border border-amber-200 bg-amber-50 p-5">
                    <h2 className="font-semibold text-amber-900">
                      Resubmit Your Application
                    </h2>

                    <p className="mt-2 text-sm leading-6 text-amber-900">
                      Your previous application was not approved.
                      Please review your information and submit
                      a new application.
                    </p>

                    {profile.verification_rejection_reason && (
                      <p className="mt-3 text-sm text-amber-900">
                        Reason: {profile.verification_rejection_reason}
                      </p>
                    )}
                  </div>
                )}

                <SellerApplicationForm
                  profile={profile}
                  onSubmitted={setProfile}
                />
              </div>
            )}

            {!loading && isPending && (
              <div className="rounded-3xl border border-[var(--border)] bg-[var(--card)] p-8 text-center sm:p-12">
                <h2 className="text-2xl font-bold">
                  Application Received
                </h2>

                <p className="mt-4 leading-7 text-[var(--muted)]">
                  Your seller application has been submitted
                  and is awaiting verification.
                </p>

                <p className="mt-3 text-sm text-[var(--muted)]">
                  You'll be able to publish listings
                  after your seller account is approved.
                </p>

                <Link
                  href="/profile"
                  className="mt-7 inline-flex rounded-xl bg-lime-400 px-7 py-4 font-semibold text-black hover:bg-lime-300"
                >
                  View Your Profile
                </Link>
              </div>
            )}

            {!loading && isApproved && (
              <div className="rounded-3xl border border-[var(--border)] bg-[var(--card)] p-8 text-center sm:p-12">
                <h2 className="text-2xl font-bold">
                  Your Seller Account Is Approved
                </h2>

                <p className="mt-4 leading-7 text-[var(--muted)]">
                  Your seller account is verified.
                  You can now manage your marketplace listings.
                </p>

                <Link
                  href="/dashboard"
                  className="mt-7 inline-flex rounded-xl bg-lime-400 px-7 py-4 font-semibold text-black hover:bg-lime-300"
                >
                  Go to Seller Dashboard
                </Link>
              </div>
            )}

            {!loading &&
              profile?.role === "employer" && (
                <div className="rounded-3xl border border-[var(--border)] bg-[var(--card)] p-8 text-center">
                  <h2 className="text-2xl font-bold">
                    Employer Account
                  </h2>

                  <p className="mt-4 text-[var(--muted)]">
                    Your account is currently registered
                    as an employer.
                  </p>

                  <Link
                    href="/profile"
                    className="mt-6 inline-block font-semibold underline"
                  >
                    View Your Profile
                  </Link>
                </div>
              )}

          </div>
        </Container>
      </section>

      <Footer />
    </main>
  )
}
