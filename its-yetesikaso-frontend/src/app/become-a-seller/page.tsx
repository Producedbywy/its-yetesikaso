
import type { Metadata } from "next"
import Image from "next/image"
import Link from "next/link"

import Container from "@/components/layout/container"
import Footer from "@/components/layout/footer"
import Navbar from "@/components/layout/navbar"
import SellerBannerSlider from "@/components/marketplace/seller-banner-slider"
import SellerEnquiryForm from "@/components/marketplace/seller-enquiry-form"

export const metadata: Metadata = {
  title: "Become a Seller | Yetesikaso",
  description:
    "Start selling on Yetesikaso. Apply to become a seller, complete verification and reach customers across Ghana.",
}


const sellingSteps = [
  {
    number: "1",
    title: "Registration",
    description:
      "Choose an Individual or Company Seller account and enter your registration details.",
    icon: "application",
  },
  {
    number: "2",
    title: "Account Verification",
    description:
      "Verify your mobile number using an SMS code and confirm your email address.",
    icon: "verification",
  },
  {
    number: "3",
    title: "Seller Onboarding",
    description:
      "Complete your seller profile, provide Ghana Card details and add company information if applicable.",
    icon: "onboarding",
  },
  {
    number: "4",
    title: "Approval",
    description:
      "Our team reviews your seller application and confirms whether your account is approved.",
    icon: "approval",
  },
  {
    number: "5",
    title: "Start Selling",
    description:
      "Create listings and optionally request Fafameso Plus for eligible products.",
    icon: "sales",
  },
  {
    number: "6",
    title: "Growth",
    description:
      "Manage your listings, connect with buyers and grow your business across Ghana.",
    icon: "growth",
  },
]


const faqs = [
  {
    question: "How do I start selling on Yetesikaso?",
    answer:
      "Choose an Individual or Company Seller account, complete your registration and verify your phone number and email address. Then complete your seller application. Once approved, you can create and publish listings.",
  },
  {
    question: "What is the difference between Individual and Company Seller accounts?",
    answer:
      "Individual Seller accounts are for people selling their own products or services. Company Seller accounts are for registered businesses and require additional company information during onboarding.",
  },
  {
    question: "What information is required for seller verification?",
    answer:
      "You will need your contact details, seller profile information and Ghana Card details. Company Sellers must also provide their company name, registration number, business address and representative information.",
  },
  {
    question: "Can I sell before my application is approved?",
    answer:
      "Seller publishing access is subject to verification and approval. Once your application is approved, you can use your Seller Dashboard to create and manage listings.",
  },
  {
    question: "What is Fafameso Plus?",
    answer:
      "Fafameso Plus is an optional Yetesikaso service that allows buyers to purchase approved listings through online checkout, with delivery coordinated by Yetesikaso.",
  },
  {
    question: "How do I activate Fafameso Plus?",
    answer:
      "Once your seller account is verified, you can request Fafameso Plus when creating or editing a listing. Each request is reviewed by Yetesikaso before online purchasing becomes available for that listing.",
  },
  {
    question: "Do I need a separate Fafameso Plus account?",
    answer:
      "No. Fafameso Plus is an optional service requested for individual listings. You can continue using standard listings without applying for Fafameso Plus.",
  },
]

function StepIcon({ type }: { type: string }) {
  return (
    <svg
      viewBox="0 0 48 48"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-11 w-11"
      aria-hidden="true"
    >
      {type === "application" && (
        <>
          <rect x="10" y="7" width="28" height="35" rx="3" />
          <path d="M17 7V4h14v3M17 18h14M17 25h10M17 32h8" />
          <path d="m30 33 8-8 3 3-8 8-5 2z" />
        </>
      )}

      {type === "verification" && (
        <>
          <rect x="5" y="9" width="38" height="30" rx="4" />
          <circle cx="16" cy="22" r="5" />
          <path d="M9 33c1-5 13-5 14 0M28 18h9M28 24h9" />
          <path d="m29 31 3 3 6-7" />
        </>
      )}

      {type === "approval" && (
        <>
          <path d="M24 4 39 10v13c0 10-6 16-15 21C15 39 9 33 9 23V10z" />
          <path d="m16 24 6 6 11-12" />
        </>
      )}

      {type === "onboarding" && (
        <>
          <rect x="6" y="8" width="36" height="27" rx="2" />
          <path d="M3 40h42M18 35v5M30 35v5" />
          <path d="M14 17h20M14 23h12M14 29h16" />
        </>
      )}

      {type === "sales" && (
        <>
          <path d="M10 17h28l-3 25H13z" />
          <path d="M17 19v-7a7 7 0 0 1 14 0v7" />
          <path d="m18 29 5 5 8-9" />
        </>
      )}

      {type === "growth" && (
        <>
          <path d="M7 39V27M17 39V21M27 39V14M37 39V7" />
          <path d="M5 18 17 10l9 5L41 3" />
          <path d="M33 3h8v8" />
        </>
      )}
    </svg>
  )
}

export default function BecomeASellerPage() {
  return (
    <>
      <Navbar />

      <main>
        {/* LARGE BANNER SLIDER */}
        <SellerBannerSlider />

        {/* SELLER INTRODUCTION */}
        <section className="py-20 sm:py-24 lg:py-28">
          <Container>
            <div className="grid items-center gap-12 lg:grid-cols-2 lg:gap-20">
              <div>
                <p className="mb-5 text-sm font-bold uppercase tracking-[0.16em] text-lime-600 dark:text-lime-400">
                  Ghana&apos;s online marketplace
                </p>

                <h1 className="max-w-xl text-4xl font-bold leading-[1.12] tracking-tight sm:text-5xl lg:text-[56px]">
                  Grow your business with Yetesikaso.
                </h1>

                <p className="mt-6 max-w-xl text-lg leading-8 text-[var(--muted)]">
                  Join a growing marketplace connecting sellers with
                  customers across Ghana. Showcase your products and
                  services, manage your listings and discover new
                  opportunities to grow.
                </p>

                <div className="mt-8 flex flex-wrap items-center gap-4">
                  <Link
                    href="/register/seller"
                    className="inline-flex min-h-12 items-center justify-center rounded-xl bg-[var(--primary)] px-8 py-3 text-sm font-bold text-[#111827] transition hover:bg-[var(--primary-dark)]"
                  >
                    Become a seller
                  </Link>

                  <Link
                    href="/login/seller"
                    className="text-sm font-semibold underline underline-offset-4 transition hover:text-lime-600"
                  >
                    Already registered? Log in
                  </Link>
                </div>
              </div>

              <div className="relative h-[350px] overflow-hidden rounded-2xl sm:h-[450px] lg:h-[490px]">
                <Image
                  src="/images/hero/marketplace.jpg"
                  alt="Explore products and selling opportunities on Yetesikaso"
                  fill
                  sizes="(max-width: 1024px) 100vw, 50vw"
                  className="object-cover"
                />
              </div>
            </div>
          </Container>
        </section>

        {/* SIX-STEP SELLER PROCESS */}
        <section className="bg-[var(--primary)] py-14 text-[#111827] sm:py-16">
          <div className="mx-auto max-w-[1500px] px-5 sm:px-8">
            <h2 className="text-center font-serif text-xl font-medium uppercase tracking-wide sm:text-2xl">
              Start selling online in just a few easy steps
            </h2>

            <div className="mt-14 grid grid-cols-2 gap-x-5 gap-y-12 sm:grid-cols-3 lg:grid-cols-6 lg:gap-x-6">
              {sellingSteps.map((step) => (
                <div
                  key={step.number}
                  className="flex flex-col items-center text-center"
                >
                  <div className="relative flex h-24 w-24 items-center justify-center rounded-full border-2 border-slate-700 bg-white text-slate-800 shadow-sm">
                    <StepIcon type={step.icon} />

                    <span className="absolute -left-2 -top-3 flex h-10 w-10 items-center justify-center rounded-full border-2 border-slate-500 bg-slate-700 text-lg font-bold text-white">
                      {step.number}
                    </span>
                  </div>

                  <h3 className="mt-8 font-serif text-[23px] font-medium">
                    {step.title}
                  </h3>

                  <p className="mt-5 max-w-[210px] text-sm leading-6">
                    {step.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* FAFAMESO PLUS FOR SELLERS */}
        <section className="bg-[#073A78] py-16 text-white sm:py-20">
          <Container>
            <div className="grid items-center gap-12 lg:grid-cols-2 lg:gap-16">
              <div>
                <span className="inline-flex rounded-full border border-[#F58220]/50 bg-[#F58220]/15 px-4 py-2 text-xs font-bold uppercase tracking-[0.16em] text-[#ffb36b]">
                  Optional Seller Service
                </span>

                <h2 className="mt-6 text-4xl font-bold leading-tight tracking-tight sm:text-5xl">
                  Sell more conveniently with{" "}
                  <span className="text-[#ffb36b]">
                    Fafameso Plus.
                  </span>
                </h2>

                <p className="mt-6 text-lg leading-8 text-blue-100">
                  Give customers an easier way to buy your
                  products through Yetesikaso, with online
                  payments and coordinated delivery.
                </p>

                <p className="mt-4 leading-8 text-blue-100">
                  Fafameso Plus is an optional service
                  available for eligible listings. Once
                  your seller account is verified, you can
                  request Fafameso Plus when creating or
                  editing a listing.
                </p>

                <p className="mt-4 leading-8 text-blue-100">
                  Approved listings support online checkout
                  through Paystack, with Yetesikaso
                  coordinating delivery after payment.
                </p>

                <div className="mt-9 flex flex-wrap gap-4">
                  <Link
                    href="/fafameso-plus"
                    className="inline-flex min-h-12 items-center justify-center rounded-xl bg-[#F58220] px-7 py-3 font-bold text-[#073A78] transition hover:bg-[#ff9b47]"
                  >
                    Discover Fafameso Plus
                  </Link>

                  <Link
                    href="/register/seller"
                    className="inline-flex min-h-12 items-center justify-center rounded-xl border border-white/50 px-7 py-3 font-bold text-white transition hover:bg-white/10"
                  >
                    Become a Seller
                  </Link>
                </div>
              </div>

              <div className="rounded-3xl border border-white/20 bg-white/10 p-6 sm:p-8">
                <h3 className="text-2xl font-bold">
                  How sellers get started
                </h3>

                <div className="mt-8 space-y-7">
                  <div className="flex gap-5">
                    <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#F58220] text-lg font-bold text-[#073A78]">
                      01
                    </span>

                    <div>
                      <h4 className="font-bold">
                        Become a verified seller
                      </h4>
                      <p className="mt-2 text-sm leading-7 text-blue-100">
                        Register as an Individual or Company
                        Seller and complete your identity
                        verification.
                      </p>
                    </div>
                  </div>

                  <div className="flex gap-5">
                    <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#F58220] text-lg font-bold text-[#073A78]">
                      02
                    </span>

                    <div>
                      <h4 className="font-bold">
                        Request Fafameso Plus
                      </h4>
                      <p className="mt-2 text-sm leading-7 text-blue-100">
                        Choose the Fafameso Plus option
                        when creating or editing an
                        eligible listing.
                      </p>
                    </div>
                  </div>

                  <div className="flex gap-5">
                    <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#F58220] text-lg font-bold text-[#073A78]">
                      03
                    </span>

                    <div>
                      <h4 className="font-bold">
                        Get approved
                      </h4>
                      <p className="mt-2 text-sm leading-7 text-blue-100">
                        Yetesikaso reviews your request.
                        Once approved, your listing
                        becomes eligible for online
                        purchases and coordinated delivery.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="mt-8 rounded-xl border border-white/20 bg-[#052C5A] p-5">
                  <p className="text-sm font-semibold text-[#ffb36b]">
                    No separate account required
                  </p>

                  <p className="mt-2 text-sm leading-7 text-blue-100">
                    Fafameso Plus is requested per listing.
                    You can continue publishing standard
                    listings without using the service.
                  </p>
                </div>
              </div>
            </div>
          </Container>
        </section>

        {/* FAQ */}
        <section className="py-20 sm:py-24 lg:py-28">
          <Container>
            <div className="grid gap-12 lg:grid-cols-[0.8fr_1.2fr] lg:gap-20">
              <div>
                <p className="mb-5 text-sm font-bold uppercase tracking-[0.16em] text-lime-600 dark:text-lime-400">
                  FAQ
                </p>

                <h2 className="text-4xl font-bold tracking-tight sm:text-5xl">
                  Ask us anything.
                </h2>

                <p className="mt-6 max-w-md text-lg leading-8 text-[var(--muted)]">
                  Have questions about becoming a seller, verification
                  or managing your listings? We&apos;re here to help you
                  get started with confidence.
                </p>

                <Link
                  href="/support"
                  className="mt-8 inline-flex min-h-12 items-center justify-center rounded-full bg-[var(--primary)] px-8 text-sm font-bold text-[#111827] transition hover:bg-[var(--primary-dark)]"
                >
                  Contact Support
                </Link>
              </div>

              <div className="space-y-4">
                {faqs.map((faq, index) => (
                  <details
                    key={faq.question}
                    open={index === 0}
                    className="group overflow-hidden rounded-2xl border border-[var(--border)] bg-[var(--card)]"
                  >
                    <summary className="flex cursor-pointer list-none items-center justify-between gap-5 bg-[var(--background)] px-6 py-6 font-semibold marker:hidden [&::-webkit-details-marker]:hidden">
                      <span>{faq.question}</span>

                      <span
                        aria-hidden="true"
                        className="text-2xl font-light text-lime-600 transition-transform group-open:rotate-180"
                      >
                        ⌄
                      </span>
                    </summary>

                    <div className="border-t border-[var(--border)] px-6 py-6">
                      <p className="leading-8 text-[var(--muted)]">
                        {faq.answer}
                      </p>
                    </div>
                  </details>
                ))}
              </div>
            </div>
          </Container>
        </section>


        {/* SELLER CONTACT SECTION */}
        <section
          id="seller-support"
          className="border-t border-[var(--border)] bg-[var(--card)] py-20 sm:py-24 lg:py-28"
        >
          <Container>
            <div className="grid items-start gap-12 lg:grid-cols-2 lg:gap-20">
              <div>
                <p className="mb-5 text-sm font-bold uppercase tracking-[0.16em] text-lime-600 dark:text-lime-400">
                  Get in touch
                </p>

                <h2 className="max-w-lg text-4xl font-bold leading-tight tracking-tight sm:text-5xl">
                  We&apos;d love to hear from you.
                </h2>

                <p className="mt-6 max-w-lg text-lg leading-8 text-[var(--muted)]">
                  Whether you&apos;re preparing to become a seller,
                  checking your application or looking for marketplace
                  assistance, the Yetesikaso team is here to help.
                </p>
              </div>

              <SellerEnquiryForm />
            </div>
          </Container>
        </section>
      </main>

      <Footer />
    </>
  )
}
