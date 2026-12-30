"use client";

/**
 * Where the sign-in code goes: phone (country, number, delivery channel) or
 * e-mail, and which of them work right now for the chosen country
 * (GET /v1/auth/login-options; a failed first check offers everything). The
 * method starts as the one of the page's first HTML (openingMethod.ts) and
 * changes only when the visitor changes it. An answer that arrives later
 * and says that the method shown cannot deliver leaves its form in place:
 * the form explains, offers the other method and cannot send. The answer
 * for no country comes first, the chosen country's next. What is the same
 * for every country (whether e-mail delivers, whether any phone channel is
 * set up, sign-in being down, the documents) keeps the last answer while
 * the next one loads or after it failed, so those notices stay put. What
 * depends on the country (its phone channels, a country where sign-up is
 * restricted) waits for the country's own answer.
 */

import { useState } from "react";

import { useCountries } from "@/api/catalog";
import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import type { OtpDeliveryChannel } from "@/api/types";
import type { MessageKey } from "@/i18n/translate";
import { guessCountryCode, isCountryAvailable, type LoginMethod } from "@/lib/countries";
import { contradictsCallingCode, splitInternationalNumber } from "@/lib/internationalNumber";

import {
  canSendLoginCode,
  chooseDeliveryChannel,
  isEmailLoginOffered,
  isSignInUnavailable,
  type LoginOptions,
  phoneLoginBlock,
} from "./loginOptions";

export function useDestination(openingMethod: LoginMethod) {
  const countries = useCountries();
  const [method, setChosenMethod] = useState<LoginMethod>(openingMethod);
  const [chosenChannel, setChosenChannel] = useState<OtpDeliveryChannel | null>(null);
  const [chosenCountry, setChosenCountry] = useState<string | null>();
  const [phoneNumber, setPhoneNumber] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState<MessageKey | null>(null);

  const countryList = countries.data?.countries ?? [];
  const guessedCountry =
    countryList.length > 0 && typeof navigator !== "undefined"
      ? guessCountryCode(
          navigator.languages ?? [navigator.language],
          countryList.filter(isCountryAvailable).map((country) => country.country_code),
        )
      : null;
  const countryCode = chosenCountry === undefined ? guessedCountry : chosenCountry;
  const country = countryList.find((item) => item.country_code === countryCode);

  const loginOptions = useQuery(queryKeys.auth.loginOptions(countryCode ?? null), () =>
    api.GET("/v1/auth/login-options", { params: { query: countryCode ? { country_code: countryCode } : {} } }),
  );
  /** The chosen country's own answer: its phone channels. */
  const options = loginOptions.data;
  /** The last answer of any country, for what is the same in all of them. */
  const lastOptions = useLastAnswer(options);
  const phoneBlock = phoneLoginBlock(options, lastOptions);
  const phoneChannels = options?.phone_channels ?? [];
  const isUnavailable = isSignInUnavailable(lastOptions);

  return {
    countries,
    countryList,
    countryCode,
    country,
    method,
    isEmailOffered: isEmailLoginOffered(lastOptions),
    phoneBlock,
    phoneChannels,
    deliveryChannel: chooseDeliveryChannel(phoneChannels, chosenChannel),
    isUnavailable,
    /** The terms and privacy policy the code step's acceptance line names. */
    termsVersion: lastOptions?.terms_version ?? null,
    privacyVersion: lastOptions?.privacy_version ?? null,
    canSend: canSendLoginCode(method, options, lastOptions),
    phoneNumber,
    email,
    error,
    setError,
    setChannel: setChosenChannel,
    /** Each change clears the error shown under the field. */
    setMethod: (value: LoginMethod) => {
      setChosenMethod(value);
      setError(null);
    },
    setCountry: (value: string | null) => {
      setChosenCountry(value);
      setError(null);
    },
    /** A number typed or autofilled with its code ("+39 351…") moves the code into the country picker. */
    setPhoneNumber: (value: string) => {
      const international = splitInternationalNumber(value, countryList, countryCode ?? null);
      if (international) {
        setChosenCountry(international.countryCode);
      } else if (country && contradictsCallingCode(value, country.calling_code)) {
        setChosenCountry(null);
      }
      setPhoneNumber(international ? international.nationalNumber : value);
      setError(null);
    },
    setEmail: (value: string) => {
      setEmail(value);
      setError(null);
    },
  };
}

/** The last answer that came, of any country: it stays while the next one loads and when that one fails. */
function useLastAnswer(answer: LoginOptions | undefined): LoginOptions | undefined {
  const [last, setLast] = useState(answer);
  if (answer !== undefined && answer !== last) {
    setLast(answer);
  }
  return answer ?? last;
}

export type Destination = ReturnType<typeof useDestination>;
