"use client"

import { useState, type FormEvent } from "react"
import Link from "next/link"

import {
  upgradeAccount,
  type SellerProfile,
} from "@/lib/api/seller"

type SellerType = "individual" | "company"

type Props = {
  profile: SellerProfile
  onSubmitted?: (profile: SellerProfile) => void
}

type FormData = {
  display_name: string
  phone: string
  location: string
  bio: string
  company_name: string
  registration_number: string
  business_address: string
  representative_position: string
  ghana_card_name: string
  ghana_card_number: string
}

export default function SellerApplicationForm({
  profile,
  onSubmitted,
}: Props) {
  const initialType: SellerType =
    profile.seller_type === "company" ||
    profile.registration_intent === "seller_company"
      ? "company"
      : "individual"

  const [sellerType, setSellerType] =
    useState<SellerType>(initialType)

  const [form, setForm] = useState<FormData>({
    display_name: profile.display_name || "",
    phone: profile.phone || "",
    location: profile.location || "",
    bio: profile.bio || "",
    company_name: "",
    registration_number: "",
    business_address: "",
    representative_position: "",
    ghana_card_name: "",
    ghana_card_number: "",
  })

  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const [acceptedSellerTerms, setAcceptedSellerTerms] = useState(false)

  function updateField(
    field: keyof FormData,
    value: string
  ) {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }))
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (submitting || !acceptedSellerTerms) return

    setSubmitting(true)
    setError(null)

    try {
      const updated = await upgradeAccount("seller", {
        display_name: form.display_name.trim(),
        phone: form.phone.trim(),
        location: form.location.trim(),
        bio: form.bio.trim(),
        ghana_card_name: form.ghana_card_name.trim(),
        ghana_card_number: form.ghana_card_number.trim(),
        seller_type: sellerType,
        seller_terms_accepted: acceptedSellerTerms,


        ...(sellerType === "company"
          ? {
              company_name: form.company_name.trim(),
              registration_number:
                form.registration_number.trim(),
              business_address:
                form.business_address.trim(),
              representative_position:
                form.representative_position.trim(),
            }
          : {}),
      })

      setSuccess(true)

      setForm((previous) => ({
        ...previous,
        ghana_card_name: "",
        ghana_card_number: "",
      }))

      onSubmitted?.(updated)
    } catch (err: unknown) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to submit your seller application."
      )
    } finally {
      setSubmitting(false)
    }
  }

  if (success) {
    return (
      <div
        role="status"
        className="rounded-2xl border border-lime-200 bg-lime-50 p-8 text-center"
      >
        <h2 className="text-2xl font-bold text-lime-900">
          Application Submitted
        </h2>

        <p className="mt-4 leading-7 text-lime-900">
          Your seller application has been received
          and is awaiting verification.
        </p>

        <p className="mt-3 text-sm text-lime-800">
          You can publish listings once your
          seller account has been approved.
        </p>
      </div>
    )
  }

  const inputClass =
    "w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-4 py-3 outline-none focus:border-lime-500 disabled:opacity-50"

  const fields: {
    key: keyof FormData
    label: string
    maxLength: number
    required: boolean
  }[] = [
    {
      key: "display_name",
      label: "Seller Display Name",
      maxLength: 150,
      required: true,
    },
    {
      key: "phone",
      label: "Contact Phone",
      maxLength: 30,
      required: false,
    },
    {
      key: "location",
      label: "Location",
      maxLength: 150,
      required: false,
    },
  ]

  const companyFields: {
    key: keyof FormData
    label: string
    maxLength: number
  }[] = [
    {
      key: "company_name",
      label: "Registered Company Name",
      maxLength: 200,
    },
    {
      key: "registration_number",
      label: "Business Registration Number",
      maxLength: 100,
    },
    {
      key: "business_address",
      label: "Business Address",
      maxLength: 500,
    },
    {
      key: "representative_position",
      label: "Authorised Representative's Position",
      maxLength: 100,
    },
  ]

  return (
    <form onSubmit={handleSubmit} className="space-y-7">
      <div>
        <h2 className="text-2xl font-bold">
          Complete Your Seller Application
        </h2>

        <p className="mt-2 text-sm leading-6 text-[var(--muted)]">
          Provide your seller information and identity
          details for verification.
        </p>
      </div>

      <fieldset className="space-y-3">
        <legend className="mb-3 font-semibold">
          Seller Account Type
        </legend>

        <div className="grid gap-3 sm:grid-cols-2">
          {(
            [
              ["individual", "Individual Seller"],
              ["company", "Company Seller"],
            ] as const
          ).map(([value, label]) => (
            <label
              key={value}
              className="flex cursor-pointer items-center gap-3 rounded-xl border border-[var(--border)] p-4"
            >
              <input
                type="radio"
                name="seller_type"
                checked={sellerType === value}
                onChange={() => setSellerType(value)}
                disabled={submitting}
                className="accent-lime-500"
              />
              <span className="text-sm font-medium">
                {label}
              </span>
            </label>
          ))}
        </div>
      </fieldset>

      <div className="space-y-4">
        <h3 className="text-lg font-semibold">
          Seller Information
        </h3>

        {fields.map((field) => (
          <div key={field.key}>
            <label
              htmlFor={`seller-${field.key}`}
              className="mb-2 block text-sm font-medium"
            >
              {field.label}
            </label>

            <input
              id={`seller-${field.key}`}
              value={form[field.key]}
              onChange={(event) =>
                updateField(field.key, event.target.value)
              }
              maxLength={field.maxLength}
              required={field.required}
              disabled={submitting}
              className={inputClass}
            />
          </div>
        ))}

        <div>
          <label
            htmlFor="seller-bio"
            className="mb-2 block text-sm font-medium"
          >
            About Your Business or Services
          </label>

          <textarea
            id="seller-bio"
            value={form.bio}
            onChange={(event) =>
              updateField("bio", event.target.value)
            }
            rows={3}
            maxLength={1000}
            disabled={submitting}
            className={inputClass}
          />
        </div>
      </div>

      {sellerType === "company" && (
        <div className="space-y-4 rounded-2xl border border-[var(--border)] p-5">
          <h3 className="text-lg font-semibold">
            Company Information
          </h3>

          <p className="text-sm text-[var(--muted)]">
            Enter your registered business details.
            The Ghana Card must belong to the
            authorised representative applying.
          </p>

          {companyFields.map((field) => (
            <div key={field.key}>
              <label
                htmlFor={`seller-${field.key}`}
                className="mb-2 block text-sm font-medium"
              >
                {field.label}
              </label>

              <input
                id={`seller-${field.key}`}
                value={form[field.key]}
                onChange={(event) =>
                  updateField(field.key, event.target.value)
                }
                maxLength={field.maxLength}
                required
                disabled={submitting}
                className={inputClass}
              />
            </div>
          ))}
        </div>
      )}

      <div className="space-y-4 rounded-2xl border border-[var(--border)] p-5">
        <h3 className="text-lg font-semibold">
          Ghana Card Verification
        </h3>

        <p className="text-sm leading-6 text-[var(--muted)]">
          Enter the full name and Ghana Card number
          of the person applying. These details
          will be submitted for manual verification.
        </p>

        <div>
          <label
            htmlFor="seller-ghana-card-name"
            className="mb-2 block text-sm font-medium"
          >
            Full Name on Ghana Card
          </label>

          <input
            id="seller-ghana-card-name"
            value={form.ghana_card_name}
            onChange={(event) =>
              updateField(
                "ghana_card_name",
                event.target.value
              )
            }
            maxLength={150}
            autoComplete="off"
            required
            disabled={submitting}
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor="seller-ghana-card-number"
            className="mb-2 block text-sm font-medium"
          >
            Ghana Card Number
          </label>

          <input
            id="seller-ghana-card-number"
            value={form.ghana_card_number}
            onChange={(event) =>
              updateField(
                "ghana_card_number",
                event.target.value
              )
            }
            maxLength={50}
            autoComplete="off"
            required
            disabled={submitting}
            className={inputClass}
          />
        </div>
      </div>


      <label className="flex cursor-pointer items-start gap-3 rounded-2xl border border-[var(--border)] bg-[var(--background)] p-5">
        <input
          type="checkbox"
          checked={acceptedSellerTerms}
          onChange={(event) =>
            setAcceptedSellerTerms(event.target.checked)
          }
          required
          disabled={submitting}
          className="mt-1 h-4 w-4 accent-lime-500"
        />

        <span className="text-sm leading-6 text-[var(--muted)]">
          I confirm that I have read and agree to the{" "}
          <Link
            href="/seller-terms"
            target="_blank"
            rel="noopener noreferrer"
            className="font-semibold text-[var(--foreground)] underline"
          >
            Yetesikaso Seller Terms and Conditions
          </Link>.
        </span>
      </label>



      {error && (
        <p
          role="alert"
          className="rounded-xl bg-red-50 p-4 text-sm text-red-700"
        >
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={submitting || !acceptedSellerTerms}
        className="w-full rounded-xl bg-lime-400 px-6 py-4 font-semibold text-black transition hover:bg-lime-300 disabled:opacity-50"
      >
        {submitting
          ? "Submitting Application..."
          : "Submit Seller Application"}
      </button>
    </form>
  )
}
