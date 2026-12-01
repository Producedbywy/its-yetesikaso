import type { Metadata } from "next"
import Link from "next/link"

import Container from "@/components/layout/container"
import Footer from "@/components/layout/footer"
import Navbar from "@/components/layout/navbar"

export const metadata: Metadata = {
  title: "Seller Terms and Conditions | Yetesikaso",
  description: "Seller Terms and Conditions for individual and company sellers on Yetesikaso.",
}

type TermsBlock =
  | { kind: "paragraph"; text: string }
  | { kind: "bullets" | "numbered"; items: string[] }

type TermsSection = {
  number: number
  heading: string
  blocks: TermsBlock[]
}

// Client-provided legal draft, for review before becoming effective.
const sections: TermsSection[] = [
  {
    "number": 1,
    "heading": "Introduction",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "These Seller Terms and Conditions govern the registration and use of YetesiKaso.com by individuals and businesses wishing to advertise, offer, sell, rent, exchange or otherwise trade products and services through the platform."
      },
      {
        "kind": "paragraph",
        "text": "By registering as a seller or using seller services, you agree to comply with these terms, the platform’s policies and applicable laws."
      }
    ]
  },
  {
    "number": 2,
    "heading": "Definitions",
    "blocks": [
      {
        "kind": "bullets",
        "items": [
          "Platform: YetesiKaso.com and its associated applications and services.",
          "Seller: An individual or business authorised to use the platform to advertise or offer goods or services.",
          "Buyer: A person or business seeking to purchase or obtain goods or services.",
          "Individual Seller: A person selling in a private capacity.",
          "Professional Merchant: A business or person trading commercially.",
          "Listing: An advertisement or offer published on the platform.",
          "Transaction: An agreed purchase, rental, exchange or other commercial arrangement.",
          "Platform Services: Marketplace listings, seller accounts, advertising, discovery, communication and integrated third-party services."
        ]
      }
    ]
  },
  {
    "number": 3,
    "heading": "Eligibility and registration",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "To register, a seller must:"
      },
      {
        "kind": "numbered",
        "items": [
          "Meet applicable legal age and eligibility requirements.",
          "Provide accurate registration information.",
          "Maintain a valid email address or mobile number.",
          "Complete applicable verification procedures.",
          "Accept the platform’s policies.",
          "Have legal authority to offer the advertised goods or services."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Businesses must provide accurate business and representative information."
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may reject, restrict or suspend an application where necessary for legal compliance, security or marketplace integrity."
      }
    ]
  },
  {
    "number": 4,
    "heading": "Seller account responsibilities",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Each seller is responsible for:"
      },
      {
        "kind": "bullets",
        "items": [
          "Maintaining account confidentiality.",
          "Protecting login credentials.",
          "Keeping registration details current.",
          "Reporting suspected account compromise.",
          "Ensuring authorised persons use business accounts.",
          "Not impersonating another individual or business.",
          "Not creating accounts to evade previous restrictions."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Sellers must notify YetesiKaso promptly of suspected unauthorised account activity."
      }
    ]
  },
  {
    "number": 5,
    "heading": "Seller categories",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "The platform may offer separate account features for:"
      },
      {
        "kind": "bullets",
        "items": [
          "Individual sellers.",
          "Verified individual sellers.",
          "Professional merchants.",
          "Wholesalers.",
          "Refurbishers.",
          "Rental operators.",
          "Automotive dealers.",
          "Property advertisers.",
          "Service providers."
        ]
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may introduce additional seller categories and category-specific requirements."
      }
    ]
  },
  {
    "number": 6,
    "heading": "Listing requirements",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Every seller must ensure that listings:"
      },
      {
        "kind": "bullets",
        "items": [
          "Describe the actual goods or services offered.",
          "Use accurate titles and descriptions.",
          "Display genuine photographs where required.",
          "State accurate prices and relevant charges.",
          "Disclose defects and material limitations.",
          "Indicate availability accurately.",
          "Appear in the correct category.",
          "Comply with applicable product and advertising laws."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Sellers must not publish misleading, duplicated, fraudulent or unauthorised listings."
      }
    ]
  },
  {
    "number": 7,
    "heading": "Product ownership and authority",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Sellers warrant that they:"
      },
      {
        "kind": "bullets",
        "items": [
          "Own the goods offered or have authority to sell them.",
          "Have the necessary rights to advertise the products.",
          "Have authority to offer rental goods.",
          "Have obtained required permissions and licences.",
          "Do not knowingly offer stolen, counterfeit or unlawfully obtained goods."
        ]
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may request proof of ownership, authority or authenticity for appropriate categories."
      }
    ]
  },
  {
    "number": 8,
    "heading": "Product condition and disclosure",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Sellers must accurately describe whether products are:"
      },
      {
        "kind": "bullets",
        "items": [
          "New.",
          "Like New.",
          "Very Good.",
          "Good.",
          "Fair.",
          "Refurbished.",
          "For Parts/Repair."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Material defects, previous repairs, missing accessories and functional limitations must be disclosed."
      },
      {
        "kind": "paragraph",
        "text": "The seller must not describe a repaired or used product as new."
      }
    ]
  },
  {
    "number": 9,
    "heading": "Seller obligations to buyers",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Sellers are responsible for:"
      },
      {
        "kind": "numbered",
        "items": [
          "Providing truthful product information.",
          "Responding to legitimate enquiries.",
          "Honouring agreed prices and transaction terms.",
          "Communicating availability.",
          "Arranging delivery or collection as agreed.",
          "Providing receipts or transaction records where legally required.",
          "Handling applicable returns, refunds and warranty obligations.",
          "Complying with consumer protection legislation."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Nothing in these terms removes statutory consumer rights."
      }
    ]
  },
  {
    "number": 10,
    "heading": "Pricing and fees",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso may introduce:"
      },
      {
        "kind": "bullets",
        "items": [
          "Transaction commissions.",
          "Paid listing charges.",
          "Featured listing fees.",
          "Professional merchant subscriptions.",
          "Advertising charges.",
          "Rental transaction fees.",
          "Other disclosed commercial service charges."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Applicable charges must be communicated before the seller commits to a paid service."
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may revise its commercial tariffs prospectively, subject to applicable law and appropriate notice."
      }
    ]
  },
  {
    "number": 11,
    "heading": "Payments and settlement",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Where integrated payment services are available, sellers agree to comply with the relevant payment provider’s terms."
      },
      {
        "kind": "paragraph",
        "text": "Sellers must:"
      },
      {
        "kind": "bullets",
        "items": [
          "Provide accurate settlement information.",
          "Cooperate with required payment verification.",
          "Maintain accurate transaction records.",
          "Comply with applicable refund and cancellation procedures.",
          "Avoid fraudulent payment instructions."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Payment collection and settlement may be provided by authorised third parties. YetesiKaso does not represent itself as a licensed financial institution or escrow provider unless separately authorised."
      }
    ]
  },
  {
    "number": 12,
    "heading": "Delivery and collection",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Unless otherwise agreed, sellers are responsible for accurately describing their delivery and collection arrangements."
      },
      {
        "kind": "paragraph",
        "text": "Where third-party logistics providers are used:"
      },
      {
        "kind": "bullets",
        "items": [
          "Their applicable terms may apply.",
          "Sellers must provide accurate dispatch information.",
          "Delivery status should be updated appropriately.",
          "Returns must follow applicable platform and provider procedures."
        ]
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may coordinate logistics without necessarily taking physical possession of goods."
      }
    ]
  },
  {
    "number": 13,
    "heading": "Rentals and exchanges",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Rental operators must disclose:"
      },
      {
        "kind": "bullets",
        "items": [
          "Rental duration.",
          "Rental price.",
          "Deposits, where applicable.",
          "Collection and return arrangements.",
          "Damage and loss conditions.",
          "Cancellation conditions.",
          "Insurance requirements where relevant."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Exchange participants must clearly describe the goods offered and the agreed exchange terms."
      }
    ]
  },
  {
    "number": 14,
    "heading": "Prohibited products and activities",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Sellers must not advertise or trade goods or services prohibited by applicable law or YetesiKaso policy."
      },
      {
        "kind": "paragraph",
        "text": "This includes counterfeit and stolen goods, fraudulent products, unlawful weapons, prohibited substances and other restricted categories."
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may maintain a separate Prohibited and Restricted Products Policy."
      }
    ]
  },
  {
    "number": 15,
    "heading": "Intellectual property",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Sellers retain ownership of intellectual property they lawfully own."
      },
      {
        "kind": "paragraph",
        "text": "By uploading photographs, descriptions, logos and other content, sellers grant YetesiKaso a non-exclusive, limited licence to host, reproduce, display and distribute that content as reasonably necessary to operate, promote and improve the relevant marketplace services."
      },
      {
        "kind": "paragraph",
        "text": "Sellers must not upload content that infringes third-party rights."
      }
    ]
  },
  {
    "number": 16,
    "heading": "Ratings and reviews",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso may provide ratings, reviews and seller-performance indicators."
      },
      {
        "kind": "paragraph",
        "text": "Sellers must not:"
      },
      {
        "kind": "bullets",
        "items": [
          "Manipulate ratings.",
          "Purchase fraudulent reviews.",
          "Threaten customers for negative feedback.",
          "Impersonate buyers.",
          "Artificially inflate seller performance."
        ]
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may moderate content in accordance with its policies and applicable law."
      }
    ]
  },
  {
    "number": 17,
    "heading": "Verification and compliance",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso may request:"
      },
      {
        "kind": "bullets",
        "items": [
          "Identity documents.",
          "Business registration records.",
          "Relevant professional licences.",
          "Product ownership evidence.",
          "Settlement account verification.",
          "Additional documents required for regulated categories."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Sellers must provide truthful and current information."
      },
      {
        "kind": "paragraph",
        "text": "Verification does not constitute a guarantee of product authenticity, seller reliability or transaction success."
      }
    ]
  },
  {
    "number": 18,
    "heading": "Fraud prevention and account monitoring",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso may use automated and manual monitoring to detect:"
      },
      {
        "kind": "bullets",
        "items": [
          "Suspicious transactions.",
          "False identities.",
          "Duplicate advertisements.",
          "Counterfeit listings.",
          "Unusual seller activity.",
          "Payment fraud.",
          "Attempts to manipulate marketplace systems."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Where justified, YetesiKaso may remove listings, restrict account functions or suspend accounts."
      }
    ]
  },
  {
    "number": 19,
    "heading": "Suspension and termination",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso may suspend or terminate seller accounts for:"
      },
      {
        "kind": "bullets",
        "items": [
          "Material breaches of these terms.",
          "Fraud or suspected unlawful activity.",
          "Repeated misleading listings.",
          "Offering prohibited goods.",
          "Abuse of buyers or platform personnel.",
          "Failure to meet applicable verification requirements.",
          "Legal or regulatory instructions."
        ]
      },
      {
        "kind": "paragraph",
        "text": "Where appropriate, sellers will receive notice and an opportunity to appeal."
      },
      {
        "kind": "paragraph",
        "text": "Termination does not remove obligations arising from completed transactions or applicable legal requirements."
      }
    ]
  },
  {
    "number": 20,
    "heading": "Disputes and complaints",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Sellers should first use the platform’s designated support and dispute channels."
      },
      {
        "kind": "paragraph",
        "text": "YetesiKaso may facilitate communication and dispute resolution but does not automatically become a party to every buyer-seller transaction."
      },
      {
        "kind": "paragraph",
        "text": "Where applicable, statutory consumer remedies and legal rights remain available."
      }
    ]
  },
  {
    "number": 21,
    "heading": "Privacy and personal information",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "Seller information will be processed in accordance with YetesiKaso’s Privacy Policy and applicable Ghanaian data protection requirements."
      },
      {
        "kind": "paragraph",
        "text": "Sellers must not misuse buyer information or disclose personal information without an appropriate lawful basis."
      }
    ]
  },
  {
    "number": 22,
    "heading": "Platform availability and changes",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso may update, improve, suspend or discontinue features where reasonably necessary."
      },
      {
        "kind": "paragraph",
        "text": "The platform does not guarantee uninterrupted access or the availability of every service at all times."
      },
      {
        "kind": "paragraph",
        "text": "Material changes to these terms will be communicated through appropriate channels."
      }
    ]
  },
  {
    "number": 23,
    "heading": "Limitation of liability",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "To the extent permitted by applicable law, YetesiKaso is not responsible for independent seller or buyer representations, product ownership disputes, undisclosed defects or third-party service failures."
      },
      {
        "kind": "paragraph",
        "text": "Nothing in these terms excludes liability that cannot legally be excluded, including applicable statutory consumer rights and liability for fraud or wilful misconduct."
      }
    ]
  },
  {
    "number": 24,
    "heading": "Indemnification",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "To the extent permitted by law, sellers may be responsible for losses, claims and reasonable costs arising directly from their unlawful conduct, material misrepresentations, infringement of third-party rights or serious breaches of these terms."
      },
      {
        "kind": "paragraph",
        "text": "This provision does not remove YetesiKaso’s own legal responsibilities."
      }
    ]
  },
  {
    "number": 25,
    "heading": "Governing law",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "These terms will be governed by the laws of the Republic of Ghana, subject to applicable mandatory legal requirements and consumer rights."
      },
      {
        "kind": "paragraph",
        "text": "Disputes will be handled through appropriate dispute-resolution mechanisms and the competent courts or authorities in Ghana."
      }
    ]
  },
  {
    "number": 26,
    "heading": "Contact and notices",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "YetesiKaso will publish its official customer support and legal contact details on the platform before these terms become effective."
      }
    ]
  },
  {
    "number": 27,
    "heading": "Acceptance",
    "blocks": [
      {
        "kind": "paragraph",
        "text": "By creating or operating a seller account, the seller acknowledges that they have read, understood and agreed to these Seller Terms and Conditions and the applicable marketplace policies."
      }
    ]
  }
]

export default function SellerTermsPage() {
  return (
    <>
      <Navbar />
      <main className="min-h-screen bg-[var(--background)] text-[var(--foreground)]">
        <section className="border-b border-[var(--border)] bg-[var(--card)] py-14 sm:py-20">
          <Container>
            <div className="max-w-4xl">
              <p className="mb-4 text-xs font-bold uppercase tracking-[0.2em] text-[var(--muted)]">
                Legal · Sellers
              </p>
              <h1 className="text-3xl font-bold tracking-tight sm:text-5xl">
                Seller Terms and Conditions
              </h1>
              <p className="mt-4 max-w-2xl leading-7 text-[var(--muted)]">
                These terms apply to individual and business sellers using Yetesikaso.com.
              </p>
              <p className="mt-5 text-sm font-semibold text-[var(--muted)]">
                Draft for legal review · Ghana · Strategic period 2027–2031
              </p>
              <p className="mt-4 text-sm text-[var(--muted)]">
                See also our <Link href="/terms" className="font-semibold underline underline-offset-4">general Terms of Service</Link> and <Link href="/privacy" className="font-semibold underline underline-offset-4">Privacy Policy</Link>.
              </p>
            </div>
          </Container>
        </section>

        <section className="py-12 sm:py-16">
          <Container>
            <article className="mx-auto max-w-4xl space-y-10">
              {sections.map((section) => (
                <section key={section.number} id={`section-${section.number}`} className="scroll-mt-28 border-b border-[var(--border)] pb-9 last:border-0">
                  <h2 className="mb-5 text-xl font-bold tracking-tight sm:text-2xl">
                    {section.number}. {section.heading}
                  </h2>
                  <div className="space-y-4 text-sm leading-7 text-[var(--foreground)] sm:text-base">
                    {section.blocks.map((block, index) => {
                      if (block.kind === "paragraph") {
                        return <p key={index}>{block.text}</p>
                      }
                      if (block.kind === "numbered") {
                        return (
                          <ol key={index} className="list-decimal space-y-2 pl-6">
                            {block.items.map((item, itemIndex) => (
                              <li key={itemIndex}>{item}</li>
                            ))}
                          </ol>
                        )
                      }
                      return (
                        <ul key={index} className="list-disc space-y-2 pl-6">
                          {block.items.map((item, itemIndex) => (
                            <li key={itemIndex}>{item}</li>
                          ))}
                        </ul>
                      )
                    })}
                  </div>
                </section>
              ))}
            </article>
          </Container>
        </section>
      </main>
      <Footer />
    </>
  )
}
