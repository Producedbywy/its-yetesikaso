
"use client"

import type { DeliveryDetails } from "@/lib/api/cart"

type DeliveryDetailsFormProps = {
  value: DeliveryDetails
  onChange: (details: DeliveryDetails) => void
  disabled?: boolean
  idPrefix?: string
}

export function getDeliveryDetailsError(
  details: DeliveryDetails
): string | null {
  if (!details.delivery_recipient_name.trim()) {
    return "Please enter the recipient's name."
  }

  const phoneDigits = details.delivery_phone.replace(/\D/g, "")

  if (phoneDigits.length < 9 || phoneDigits.length > 15) {
    return "Please enter a valid delivery phone number."
  }

  if (!details.delivery_region.trim()) {
    return "Please enter the delivery region."
  }

  if (!details.delivery_city.trim()) {
    return "Please enter the delivery city or town."
  }

  if (!details.delivery_address.trim()) {
    return "Please enter the delivery address."
  }

  return null
}

export default function DeliveryDetailsForm({
  value,
  onChange,
  disabled = false,
  idPrefix = "delivery",
}: DeliveryDetailsFormProps) {
  function updateField(
    field: keyof DeliveryDetails,
    fieldValue: string
  ) {
    onChange({
      ...value,
      [field]: fieldValue,
    })
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-4 py-3 text-[var(--foreground)] outline-none transition focus:border-lime-500 disabled:cursor-not-allowed disabled:opacity-60"

  return (
    <section className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6">
      <div>
        <h2 className="text-xl font-semibold">
          Delivery Information
        </h2>

        <p className="mt-2 text-sm leading-6 text-[var(--muted)]">
          Fafameso Plus orders include delivery coordination
          through Yetesikaso. Provide the details needed
          to arrange delivery after payment.
        </p>
      </div>

      <div className="mt-6 space-y-5">
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label
              htmlFor={`${idPrefix}-recipient`}
              className="block text-sm font-medium"
            >
              Recipient Name *
            </label>

            <input
              id={`${idPrefix}-recipient`}
              type="text"
              autoComplete="shipping name"
              maxLength={150}
              required
              disabled={disabled}
              value={value.delivery_recipient_name}
              onChange={(event) =>
                updateField(
                  "delivery_recipient_name",
                  event.target.value
                )
              }
              placeholder="Full name"
              className={inputClass}
            />
          </div>

          <div>
            <label
              htmlFor={`${idPrefix}-phone`}
              className="block text-sm font-medium"
            >
              Contact Phone Number *
            </label>

            <input
              id={`${idPrefix}-phone`}
              type="tel"
              autoComplete="shipping tel"
              maxLength={30}
              required
              disabled={disabled}
              value={value.delivery_phone}
              onChange={(event) =>
                updateField(
                  "delivery_phone",
                  event.target.value
                )
              }
              placeholder="024 XXX XXXX"
              className={inputClass}
            />
          </div>
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label
              htmlFor={`${idPrefix}-region`}
              className="block text-sm font-medium"
            >
              Region *
            </label>

            <input
              id={`${idPrefix}-region`}
              type="text"
              autoComplete="shipping address-level1"
              maxLength={100}
              required
              disabled={disabled}
              value={value.delivery_region}
              onChange={(event) =>
                updateField(
                  "delivery_region",
                  event.target.value
                )
              }
              placeholder="Greater Accra"
              className={inputClass}
            />
          </div>

          <div>
            <label
              htmlFor={`${idPrefix}-city`}
              className="block text-sm font-medium"
            >
              City / Town *
            </label>

            <input
              id={`${idPrefix}-city`}
              type="text"
              autoComplete="shipping address-level2"
              maxLength={100}
              required
              disabled={disabled}
              value={value.delivery_city}
              onChange={(event) =>
                updateField(
                  "delivery_city",
                  event.target.value
                )
              }
              placeholder="Accra"
              className={inputClass}
            />
          </div>
        </div>

        <div>
          <label
            htmlFor={`${idPrefix}-address`}
            className="block text-sm font-medium"
          >
            Delivery Address / Landmark *
          </label>

          <textarea
            id={`${idPrefix}-address`}
            autoComplete="shipping street-address"
            maxLength={1000}
            required
            disabled={disabled}
            rows={3}
            value={value.delivery_address}
            onChange={(event) =>
              updateField(
                "delivery_address",
                event.target.value
              )
            }
            placeholder="Street, house number, area and nearest landmark"
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor={`${idPrefix}-instructions`}
            className="block text-sm font-medium"
          >
            Additional Delivery Instructions
            <span className="ml-2 font-normal text-[var(--muted)]">
              (Optional)
            </span>
          </label>

          <textarea
            id={`${idPrefix}-instructions`}
            maxLength={1000}
            disabled={disabled}
            rows={3}
            value={value.delivery_instructions}
            onChange={(event) =>
              updateField(
                "delivery_instructions",
                event.target.value
              )
            }
            placeholder="Any additional information to help arrange delivery"
            className={inputClass}
          />
        </div>
      </div>

      <p className="mt-5 text-xs leading-5 text-[var(--muted)]">
        Fields marked * are required.
      </p>
    </section>
  )
}
