import { describe, expect, it } from "vitest";
import { createDraft, reviewFields, supportedOriginal, type OwnerDocument } from "./documentFields";

const doc: OwnerDocument = { id:"accdoc_example", kind:"receipt", media_type:"image/png", state:"needs_one_answer",
  fields:{}, created_at:0, updated_at:0, include_in_spend:false, can_retry: false, can_undo:false };

describe("owner document corrections", () => {
  it("preserves nulls and never supplies a business currency", () => {
    expect(reviewFields(createDraft(doc))).toEqual({
      amount_minor:null, subtotal_minor:null, tax_minor:null, tax_id:null, currency:null, document_date:null, category:null, vendor:null, expiry_date:null, due_date:null,
    });
  });
  it("counts only a dated figure in its confirmed currency", () => {
    const draft = { ...createDraft(doc), date:"2026-12-12", amount:"1,234", currency:"KWD", include:true };
    expect(reviewFields(draft)?.amount_minor).toBe(1234);
    expect(reviewFields({...draft,currency:"EUR"})).toBeNull();
    expect(reviewFields({...draft,date:""})).toBeNull();
    expect(reviewFields({...draft,currency:""})).toBeNull();
    expect(reviewFields({...draft,amount:"0"})?.amount_minor).toBe(0);
  });
  it("retains subtotal, tax and the printed tax ID when a different field is corrected", () => {
    const draft = createDraft({ ...doc, fields: { amount_minor: 1050, subtotal_minor: 1000, tax_minor: 50, tax_id: "TEST", currency: "USD" } });
    expect(reviewFields({ ...draft, vendor: "Supplier" })).toMatchObject({ subtotal_minor: 1000, tax_minor: 50, tax_id: "TEST" });
    expect(reviewFields({ ...draft, subtotal: "10.001" })).toBeNull();
  });
  it("caps files before encoding and sends only supported containers", () => {
    expect(supportedOriginal({size:5*1024**2,type:"application/pdf"})).toBe(true);
    expect(supportedOriginal({size:5*1024**2+1,type:"image/jpeg"})).toBe(false);
    expect(supportedOriginal({size:42,type:"image/svg+xml"})).toBe(false);
  });
});
