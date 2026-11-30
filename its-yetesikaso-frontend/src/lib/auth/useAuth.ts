
"use client"

import { useRouter } from "next/navigation"
import { useState } from "react"

import { loginUser } from "./api"
import { setTokens, clearTokens } from "./tokens"
import { getMyProfile } from "@/lib/api/seller"

type LoginResponse = {
  access?: string
  refresh?: string
  [key: string]: unknown
}

function getSafeReturnTo(returnTo?: string) {
  if (
    !returnTo ||
    !returnTo.startsWith("/") ||
    returnTo.startsWith("//")
  ) {
    return null
  }

  return returnTo
}

export function useAuth() {
  const router = useRouter()

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function login(
    username: string,
    password: string,
    returnTo?: string
  ) {
    try {
      setLoading(true)
      setError(null)

      const data = await loginUser(
        username,
        password
      ) as LoginResponse

      if (!data.access || !data.refresh) {
        throw new Error(
          "Login response is missing authentication tokens"
        )
      }

      setTokens(data.access, data.refresh)

      const profile = await getMyProfile()
      const safeReturnTo = getSafeReturnTo(returnTo)

      const isNewSeller =
        profile.role === "user" &&
        (
          profile.registration_intent === "seller_individual" ||
          profile.registration_intent === "seller_company"
        )

      if (safeReturnTo) {
        router.push(safeReturnTo)
      } else if (isNewSeller) {
        router.push("/seller/onboarding")
      } else if (!profile.onboarding_completed) {
        router.push("/profile")
      } else if (profile.role === "seller") {
        router.push("/dashboard")
      } else if (profile.role === "employer") {
        router.push("/employer/dashboard")
      } else {
        router.push("/marketplace")
      }

      return data
    } catch (err: unknown) {
      const message =
        err instanceof Error
          ? err.message
          : "Login failed"

      setError(message)
    } finally {
      setLoading(false)
    }
  }

  function logout() {
    clearTokens()
    router.push("/login")
  }

  return {
    login,
    logout,
    loading,
    error,
  }
}
