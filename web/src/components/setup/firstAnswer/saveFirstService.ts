import { api } from "@/api/client";
import { unwrap } from "@/api/result";
import { type FirstService, creationBody, firstPrice } from "@/lib/tunnel/firstService";

/** Reuse the same request keys after a dropped response or a reload. */
export async function saveFirstService(draft: FirstService, remember: (next: FirstService) => void, question: string): Promise<string | null> {
  let businessId = draft.businessId;
  if (!businessId) {
    const created = await unwrap(api.POST("/v1/assistants", {
      body: creationBody(draft), headers: { "Idempotency-Key": draft.action },
    }));
    businessId = created.business.id;
    remember({ ...draft, businessId });
  }
  const path = { business_id: businessId };
  let itemId = draft.itemId;
  if (!itemId) {
    // The private preview builds a draft from a profile. An empty patch creates
    // one without confirming hours, an address or contacts.
    await unwrap(api.PATCH("/v1/businesses/{business_id}/profile", { params: { path }, body: {} }));
    const item = await unwrap(api.POST("/v1/businesses/{business_id}/knowledge", {
      params: { path }, headers: { "Idempotency-Key": draft.action + "-offer" },
      body: { kind: draft.kind, title: draft.title, price_minor: firstPrice(draft.price, draft.currency), is_active: true },
    }));
    itemId = item.id;
    remember({ ...draft, businessId, itemId });
  }
  const answer = await unwrap(api.POST("/v1/businesses/{business_id}/test-chat", {
    params: { path }, headers: { "Idempotency-Key": draft.chatAttempt ?? draft.action + "-chat" },
    body: { text: question, session_key: draft.chatAttempt ?? draft.action },
  }));
  // A fallback inviting a human to reply is not a successful preview.
  // Its open handoff would suppress replies in the old conversation.
  if (!answer.text?.trim() || answer.is_handed_off) {
    remember({ ...draft, businessId, itemId, chatAttempt: crypto.randomUUID() });
    return null;
  }
  remember({ ...draft, businessId, itemId, reply: answer.text });
  return answer.text;
}
