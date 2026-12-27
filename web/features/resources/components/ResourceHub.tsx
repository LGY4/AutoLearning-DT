"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useTranslation } from "react-i18next";
import {
  ArrowUpRight,
  BookOpen,
  Bookmark,
  Database,
  FileText,
  LibraryBig,
  ListChecks,
  RefreshCw,
  Search,
  Sparkles,
} from "lucide-react";
import { FeaturePage, PageHeader, pageActionClass } from "@/components/layout/FeaturePage";
import { apiFetch } from "@/shared/api/client";

type ResourceType = "book" | "reading" | "document" | "notebook" | "question" | "knowledge_base";

interface ResourceItem {
  id: string;
  type: ResourceType;
  title: string;
  summary: string;
  created_at: number | null;
  updated_at: number | null;
  href: string;
  tags: string[];
  meta: Record<string, unknown>;
}

interface HubResponse {
  items: ResourceItem[];
  total: number;
  counts: Record<string, number>;
  errors: Record<string, string>;
}

const TYPE_ORDER: ResourceType[] = [
  "book",
  "reading",
  "document",
  "question",
  "notebook",
  "knowledge_base",
];

const TYPE_META: Record<
  ResourceType,
  { icon: typeof BookOpen; tile: string; labelKey: string }
> = {
  book: {
    icon: BookOpen,
    tile: "bg-amber-500/10 text-amber-600 dark:text-amber-400",
    labelKey: "Resource type Books",
  },
  reading: {
    icon: FileText,
    tile: "bg-sky-500/10 text-sky-600 dark:text-sky-400",
    labelKey: "Resource type Reading materials",
  },
  document: {
    icon: Sparkles,
    tile: "bg-violet-500/10 text-violet-600 dark:text-violet-400",
    labelKey: "Resource type Documents",
  },
  question: {
    icon: ListChecks,
    tile: "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400",
    labelKey: "Resource type Questions",
  },
  notebook: {
    icon: Bookmark,
    tile: "bg-rose-500/10 text-rose-600 dark:text-rose-400",
    labelKey: "Resource type Favorites",
  },
  knowledge_base: {
    icon: Database,
    tile: "bg-teal-500/10 text-teal-600 dark:text-teal-400",
    labelKey: "Resource type Knowledge bases",
  },
};

function num(value: unknown): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
}

function formatDate(epoch: number | null): string {
  if (!epoch) return "";
  const date = new Date(epoch * 1000);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleDateString(undefined, { year: "numeric", month: "2-digit", day: "2-digit" });
}

export default function ResourceHub() {
  const { t } = useTranslation();
  const [items, setItems] = useState<ResourceItem[]>([]);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [total, setTotal] = useState(0);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [typeFilter, setTypeFilter] = useState<"" | ResourceType>("");
  const requestRef = useRef(0);

  useEffect(() => {
    const handle = window.setTimeout(() => setDebouncedQuery(query.trim()), 250);
    return () => window.clearTimeout(handle);
  }, [query]);

  const load = useCallback(async () => {
    const requestId = ++requestRef.current;
    setLoading(true);
    setFailed(false);
    try {
      const params = new URLSearchParams();
      if (debouncedQuery) params.set("q", debouncedQuery);
      if (typeFilter) params.set("type", typeFilter);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      const response = await apiFetch(`/api/resource-hub/items${suffix}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = (await response.json()) as HubResponse;
      if (requestId !== requestRef.current) return;
      setItems(Array.isArray(data.items) ? data.items : []);
      setCounts(data.counts ?? {});
      setTotal(typeof data.total === "number" ? data.total : 0);
      setErrors(data.errors ?? {});
    } catch {
      if (requestId !== requestRef.current) return;
      setFailed(true);
      setItems([]);
    } finally {
      if (requestId === requestRef.current) setLoading(false);
    }
  }, [debouncedQuery, typeFilter]);

  useEffect(() => {
    void load();
  }, [load]);

  const totalCount = useMemo(
    () => TYPE_ORDER.reduce((sum, key) => sum + (counts[key] ?? 0), 0),
    [counts],
  );

  const activeErrorTypes = Object.keys(errors);

  return (
    <FeaturePage>
      <PageHeader
        icon={LibraryBig}
        title={t("Resource Hub")}
        description={t(
          "Every learning resource you generated — books, documents, reading materials, question banks and knowledge bases — in one place.",
        )}
        action={
          <button
            type="button"
            onClick={() => void load()}
            className={pageActionClass("secondary")}
            disabled={loading}
          >
            <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
            {t("Refresh resources")}
          </button>
        }
      />

      <div className="mb-6 flex flex-col gap-3">
        <div className="relative max-w-md">
          <Search
            size={15}
            className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]"
          />
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder={t("Search resources")}
            className="h-9 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] pl-9 pr-3 text-[13px] text-[var(--foreground)] outline-none transition-colors placeholder:text-[var(--muted-foreground)] focus:border-[var(--primary)]"
          />
        </div>
        <div className="flex flex-wrap gap-1.5" role="tablist" aria-label={t("Resource types")}>
          <button
            type="button"
            role="tab"
            aria-selected={typeFilter === ""}
            onClick={() => setTypeFilter("")}
            className={`inline-flex h-8 items-center gap-1.5 rounded-lg px-3 text-[12.5px] font-medium transition-colors ${
              typeFilter === ""
                ? "bg-[var(--primary)] text-[var(--primary-foreground)]"
                : "border border-[var(--border)] bg-[var(--card)] text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
            }`}
          >
            {t("All resources")}
            <span className="tabular-nums opacity-70">{totalCount}</span>
          </button>
          {TYPE_ORDER.map((type) => {
            const config = TYPE_META[type];
            const Icon = config.icon;
            const active = typeFilter === type;
            return (
              <button
                key={type}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => setTypeFilter(active ? "" : type)}
                className={`inline-flex h-8 items-center gap-1.5 rounded-lg px-3 text-[12.5px] font-medium transition-colors ${
                  active
                    ? "bg-[var(--primary)] text-[var(--primary-foreground)]"
                    : "border border-[var(--border)] bg-[var(--card)] text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
                }`}
              >
                <Icon size={13} />
                {t(config.labelKey)}
                <span className="tabular-nums opacity-70">{counts[type] ?? 0}</span>
              </button>
            );
          })}
        </div>
      </div>

      {activeErrorTypes.length > 0 && (
        <p className="mb-4 rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 py-2 text-[12px] text-[var(--muted-foreground)]">
          {t("Some resource sources failed to load: {{sources}}", {
            sources: activeErrorTypes.join(", "),
          })}
        </p>
      )}

      {loading && items.length === 0 ? (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, index) => (
            <div
              key={index}
              className="h-[132px] animate-pulse rounded-xl border border-[var(--border)] bg-[var(--card)]"
            />
          ))}
        </div>
      ) : failed ? (
        <div className="rounded-xl border border-[var(--border)] bg-[var(--card)] p-6 text-center text-[13px] text-[var(--muted-foreground)]">
          {t("Could not load learning resources. Try again.")}
        </div>
      ) : items.length === 0 ? (
        <div className="rounded-xl border border-dashed border-[var(--border)] bg-[var(--card)] p-8 text-center">
          <span
            aria-hidden
            className="mx-auto mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-[var(--muted)] text-[var(--muted-foreground)]"
          >
            <LibraryBig size={20} strokeWidth={1.6} />
          </span>
          <h2 className="text-[14.5px] font-semibold text-[var(--foreground)]">
            {debouncedQuery || typeFilter ? t("No matching resources") : t("No learning resources yet")}
          </h2>
          <p className="mx-auto mt-1.5 max-w-md text-[12.5px] leading-relaxed text-[var(--muted-foreground)]">
            {t(
              "Generate resources with AI chat, write documents in Co-Writer, or add materials to a knowledge base — everything you create is gathered here automatically.",
            )}
          </p>
          <div className="mt-4 flex flex-wrap justify-center gap-2">
            <Link href="/chat" className={pageActionClass("primary")}>
              {t("Go to AI chat")}
            </Link>
            <Link href="/co-writer" className={pageActionClass("secondary")}>
              {t("Start writing")}
            </Link>
            <Link href="/learning/books" className={pageActionClass("secondary")}>
              {t("Create a book")}
            </Link>
            <Link href="/knowledge-bases" className={pageActionClass("secondary")}>
              {t("Add a knowledge base")}
            </Link>
          </div>
        </div>
      ) : (
        <>
          <p className="mb-3 text-[12px] text-[var(--muted-foreground)]">
            {t("{{count}} resources", { count: total })}
          </p>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {items.map((item) => (
              <ResourceCard key={item.id} item={item} />
            ))}
          </div>
        </>
      )}
    </FeaturePage>
  );
}

function ResourceCard({ item }: { item: ResourceItem }) {
  const { t } = useTranslation();
  const config = TYPE_META[item.type] ?? TYPE_META.document;
  const Icon = config.icon;
  const updated = formatDate(item.updated_at);
  const metaPieces: string[] = [];
  if (item.type === "book") {
    const pages = num(item.meta.page_count);
    const chapters = num(item.meta.chapter_count);
    if (pages) metaPieces.push(`${pages} ${t("Resource unit pages")}`);
    if (chapters) metaPieces.push(`${chapters} ${t("Resource unit chapters")}`);
  } else if (item.type === "knowledge_base") {
    metaPieces.push(`${num(item.meta.documents)} ${t("Resource unit documents")}`);
  } else if (item.type === "notebook") {
    metaPieces.push(`${num(item.meta.record_count)} ${t("Resource unit records")}`);
  } else if (item.type === "question") {
    if (item.meta.difficulty) metaPieces.push(String(item.meta.difficulty));
    if (item.meta.result) metaPieces.push(String(item.meta.result));
  } else if (item.type === "reading") {
    if (item.meta.source_kind) metaPieces.push(String(item.meta.source_kind));
  }

  return (
    <Link
      href={item.href || "/chat"}
      className="group relative flex flex-col rounded-xl border border-[var(--border)] bg-[var(--card)] p-4 transition-all duration-150 hover:-translate-y-0.5 hover:border-[var(--foreground)]/20 hover:shadow-[0_6px_20px_-12px_rgba(0,0,0,0.25)]"
    >
      <div className="flex items-start gap-3">
        <span
          aria-hidden
          className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${config.tile}`}
        >
          <Icon size={18} strokeWidth={1.7} />
        </span>
        <div className="min-w-0 flex-1">
          <h3 className="line-clamp-1 text-[14.5px] font-medium leading-tight tracking-tight text-[var(--foreground)]">
            {item.title}
          </h3>
          <p className="mt-1 text-[11.5px] text-[var(--muted-foreground)]">
            {t(config.labelKey)}
            {metaPieces.length > 0 ? ` · ${metaPieces.join(" · ")}` : ""}
          </p>
        </div>
        <ArrowUpRight
          size={16}
          className="shrink-0 text-[var(--muted-foreground)]/40 transition-colors group-hover:text-[var(--foreground)]"
        />
      </div>
      {item.summary && (
        <p className="mt-3 line-clamp-2 text-[12.5px] leading-relaxed text-[var(--muted-foreground)]">
          {item.summary}
        </p>
      )}
      <div className="mt-auto flex items-center justify-between pt-3 text-[11px] text-[var(--muted-foreground)]/80">
        <span>{updated ? t("Updated {{date}}", { date: updated }) : ""}</span>
        {item.tags.length > 0 && (
          <span className="truncate pl-2 text-right">{item.tags.slice(0, 2).join(" · ")}</span>
        )}
      </div>
    </Link>
  );
}
