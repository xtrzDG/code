"use client";

import { Fragment } from "react";

import type { KnowledgeItemDetails } from "@/api/types";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { IconPencil, IconTrash } from "@/components/icons";
import { Switch } from "@/components/content/Switch";
import { Badge, Button, UserSentence } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { languageName } from "@/lib/format";
import { listFormat } from "@/lib/intl/formatters";
import type { ResourceView } from "@/lib/resources";

/**
 * One item: title, draft, off or erased-customer badges (with what to do),
 * price (a room type's per night),
 * duration and break, who performs it or its rooms, seasons and
 * languages; switch, edit and delete.
 */
export function KnowledgeItemRow({
  item,
  resources,
  onToggle,
  onEdit,
  onDelete,
}: {
  item: KnowledgeItemDetails;
  resources: readonly ResourceView[];
  onToggle: (isActive: boolean) => void;
  onEdit: () => void;
  onDelete: () => void;
}) {
  const { t, tp, locale } = useI18n();
  const format = useBusinessFormat();
  const hasPrice = item.price_minor !== null && item.price_minor !== undefined;
  const price = hasPrice ? format.money(item.price_minor ?? 0, item.currency_code ?? undefined) : null;
  const names = (item.performer_resource_ids ?? [])
    .map((id) => resources.find((resource) => resource.id === id)?.name)
    .filter((name): name is string => Boolean(name));
  const nameList = names.length > 0 ? listFormat(locale, { type: "conjunction" }).format(names) : null;
  const seasons = (item.seasonal_rates ?? []).length;
  const meta = [
    price && item.kind === "room_type" ? t("knowledge.offer.perNight", { price }) : price,
    item.duration_minutes ? t("knowledge.items.minutes", { count: item.duration_minutes }) : null,
    item.buffer_minutes ? t("knowledge.offer.breakValue", { count: item.buffer_minutes }) : null,
    seasons > 0 ? tp("knowledge.offer.seasonsValue", seasons) : null,
    // The rooms or the people are the business's own names (user content).
    nameList ? (
      <UserSentence text={t(item.kind === "room_type" ? "knowledge.offer.roomsList" : "knowledge.offer.performedBy")} values={{ names: nameList }} />
    ) : null,
    (item.languages ?? []).length > 0 ? (item.languages ?? []).map((language) => languageName(language, locale)).join(", ") : null,
  ].filter((part) => part !== null);

  return (
    <li className="px-4 py-2.5 sm:px-6 sm:py-3">
      <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2">
        <Button
          variant="ghost"
          className="h-auto min-h-11 min-w-11 justify-self-start px-0 py-1 text-base text-ink [&>span]:min-w-0"
          trailingIcon={<IconPencil className="size-4 shrink-0 text-ink-muted" aria-hidden />}
          aria-label={`${t("common.edit")}: ${item.title}`}
          onClick={onEdit}
        >
          <bdi dir="auto" data-user-content className="block text-start [overflow-wrap:anywhere]">{item.title}</bdi>
        </Button>
        <div className="flex shrink-0 items-center gap-1">
          <span className="flex items-center gap-1 text-sm text-ink-muted">
            <Switch
              checked={item.is_active}
              label={t("knowledge.items.useToggle", { title: item.title })}
              onChange={onToggle}
            />
            <span aria-hidden className="sm:hidden">
              {item.is_active ? t("knowledge.items.used") : t("knowledge.items.notUsed")}
            </span>
          </span>
          <Button
            variant="ghost"
            size="sm"
            aria-label={`${t("common.delete")}: ${item.title}`}
            title={t("common.delete")}
            className="min-h-11 min-w-11 hover:text-danger"
            onClick={onDelete}
          >
            <IconTrash className="size-4" aria-hidden />
          </Button>
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {!item.is_active ? (
          <Badge tone={item.source === "menu_import" ? "warning" : "neutral"}>
            {item.source === "menu_import" ? t("knowledge.items.importDraft") : t("knowledge.items.off")}
          </Badge>
        ) : null}
        {item.source === "unanswered_question" ? <Badge tone="info">{t("knowledge.items.fromQuestion")}</Badge> : null}
        {item.erased_customer_flagged_at ? <Badge tone="warning">{t("knowledge.items.erasedCustomer")}</Badge> : null}
      </div>
      {item.erased_customer_flagged_at ? (
        <p className="mt-1 text-sm text-warning">{t("knowledge.items.erasedCustomerHint")}</p>
      ) : null}
      {item.body ? (
        <p className="mt-1 line-clamp-2 text-sm break-words whitespace-pre-line text-ink-muted" dir="auto" data-user-content>
          {item.body}
        </p>
      ) : null}
      {meta.length > 0 ? (
        <p className="mt-1.5 text-sm text-ink-subtle">
          {meta.map((part, index) => (
            <Fragment key={index}>
              {index > 0 ? " · " : null}
              {part}
            </Fragment>
          ))}
        </p>
      ) : null}
    </li>
  );
}
