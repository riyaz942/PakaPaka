import { MARK_LABELS, SOURCE_OPTIONS, type ItemReview } from '../types/api';

/** What the new word list asks for this item (reports/content_marks.py); the reasons show on hover. */
export function MarkBadge({ item }: { item: ItemReview }) {
  if (!item.mark) return <span className="panel-muted">—</span>;
  return (
    <span className={`mark-badge mark-badge--${item.mark.split('-')[0]}`} title={item.markReasons.join('\n') || undefined}>
      {MARK_LABELS[item.mark] ?? item.mark}
    </span>
  );
}

/** A word's reading, and how formal it is; the full note shows on hover and in the item's details. */
export function WordNote({ item }: { item: ItemReview & { primaryForm: string } }) {
  if (!item.reading) return null;
  return (
    <span className="word-note">
      {item.reading === item.primaryForm ? null : item.reading}
      {item.registerLabel ? (
        <span className="word-note__register" title={item.registerNote ?? undefined}>
          {item.registerLabel}
        </span>
      ) : null}
    </span>
  );
}

export function MovedFrom({ item }: { item: ItemReview }) {
  return item.levelBefore ? <span className="moved-from">from L{item.levelBefore}</span> : null;
}

export function ReviewFilters({
  mark,
  source,
  onChange,
}: {
  mark: string;
  source: string;
  onChange: (key: 'mark' | 'source', value: string | null) => void;
}) {
  return (
    <>
      <select value={mark} onChange={(e) => onChange('mark', e.target.value || null)} aria-label="Mark">
        <option value="">Any mark</option>
        {Object.entries(MARK_LABELS).map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
        <option value="none">No mark</option>
      </select>
      <select value={source} onChange={(e) => onChange('source', e.target.value || null)} aria-label="Source">
        <option value="">Any source</option>
        {SOURCE_OPTIONS.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </>
  );
}
