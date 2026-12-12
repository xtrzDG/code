import type { PhoneNumberOffers, RentedPhoneNumber } from "../../_lib/phoneLine";

const PRICE = { money: { amount_minor: 500, currency_code: "GEL" }, text: "5.00 ₾", is_estimated: false };
export const AUSTIN: PhoneNumberOffers = {
  country_code: "US",
  number_type: "local",
  availability: "self_serve",
  monthly_price: PRICE,
  offers: [{ phone_number: "+15125550142", display_number: "+1 512-555-0142", offer_token: "1767225600.AAAAAAAAAAAAAAAAAAAAAA", locality: "Austin", region: "TX" }],
};
export const RENTED: RentedPhoneNumber = {
  phone_number: "+15125550142",
  display_number: "+1 512-555-0142",
  country_code: "US",
  number_type: "local",
  locality: "Austin",
  monthly_price: PRICE,
  status: "active",
  is_attached: true,
  has_answering_agent: true,
  rented_at: 1,
};
