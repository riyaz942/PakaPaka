import { useState } from 'react';
import { useApi } from '../hooks/useApi';
import {
  CONTENT_TYPE_LABELS,
  CONTENT_TYPES,
  MARK_LABELS,
  type BeginnerObjective,
  type ReportTable,
  type WordListResponse,
} from '../types/api';

/** The order of review: what a person must decide comes first. A table that is not named here comes last. */
const SECTIONS: { title: string; tables: string[] }[] = [
  { title: 'JLPT words that no card teaches', tables: ['jlpt-exc', 'jlpt-cov'] },
  { title: 'N1 evidence', tables: ['n1-counts', 'n1-review'] },
  { title: 'Words with the same spelling', tables: ['same-spelling', 'cues', 'cues-missing'] },
  { title: 'Old references', tables: ['reference-draft'] },
  { title: 'Merged and retired items', tables: ['merges', 'retired', 'retired-parts'] },
  { title: 'Coverage', tables: ['exposure', 'exposure-missing', 'anime'] },
];
const LAYER_TABLES = ['beginner-sentences', 'negative-cases'];
const FIRST_ROWS = 100;
const REBUILD = 'cd curriculum/_build && .venv/bin/python wordlist/build.py';

function ReportTableView({ table }: { table: ReportTable }) {
  const [query, setQuery] = useState('');
  const [showAll, setShowAll] = useState(false);
  const wanted = query.trim().toLowerCase();
  const rows = wanted ? table.rows.filter((row) => row.join(' ').toLowerCase().includes(wanted)) : table.rows;
  const shown = showAll ? rows : rows.slice(0, FIRST_ROWS);

  return (
    <details className="report-table">
      <summary>
        {table.title} <span className="panel-muted">({table.rows.length.toLocaleString()})</span>
      </summary>
      {table.note ? <p className="panel-muted">{table.note}</p> : null}
      {table.rows.length > 10 ? (
        <input
          type="search"
          className="search-input"
          placeholder="Search this table…"
          aria-label={`Search: ${table.title}`}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      ) : null}
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              {table.cols.map((col) => (
                <th key={col}>{col}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {shown.map((row, i) => (
              <tr key={i}>
                {row.map((cell, j) => (
                  <td key={j} className={cell === 'pending' || cell === 'open' || cell === 'FAIL' ? 'cell-todo' : undefined}>
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length > shown.length ? (
        <button type="button" className="chip" onClick={() => setShowAll(true)}>
          Show all {rows.length.toLocaleString()} rows
        </button>
      ) : null}
    </details>
  );
}

function ObjectiveCard({
  objective,
  sentences,
  onSaved,
}: {
  objective: BeginnerObjective;
  sentences: ReportTable | undefined;
  onSaved: () => void;
}) {
  const [added, setAdded] = useState('');
  const [removed, setRemoved] = useState<Set<string>>(new Set());
  const [saving, setSaving] = useState(false);
  const [errors, setErrors] = useState<string[]>([]);
  const add = added.split(/[\s、,]+/).filter(Boolean);
  const inputId = `add-${objective.id}`;

  function toggle(word: string) {
    setRemoved((prev) => {
      const next = new Set(prev);
      if (!next.delete(word)) next.add(word);
      return next;
    });
  }

  async function save() {
    setSaving(true);
    setErrors([]);
    try {
      const res = await fetch('/api/curriculum/word-list/beginner-layer', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ objectives: [{ id: objective.id, add, remove: [...removed] }] }),
      });
      const body = (await res.json()) as { ok: boolean; errors?: string[] };
      if (body.ok) onSaved();
      else setErrors(body.errors ?? ['The change was not saved.']);
    } catch (err) {
      setErrors([err instanceof Error ? err.message : 'The change was not saved.']);
    } finally {
      setSaving(false);
    }
  }

  const rows = sentences?.rows.filter((row) => row[0] === objective.id) ?? [];
  return (
    <article className="objective">
      <h4 className="objective__title">
        {objective.can_do} <span className="panel-muted">by level {objective.by_level}</span>
      </h4>
      {objective.groups.length > 0 ? (
        <p className="panel-muted">Word groups of n5_vocab.py: {objective.groups.join(', ')}</p>
      ) : null}
      <ul className="objective__sentences">
        {rows.map(([, , sentence, result, words, grammar, toCheck]) => (
          <li key={String(sentence)}>
            <span className={result === 'pass' ? 'result-pass' : 'cell-todo'}>{result}</span> {sentence}
            {words || grammar ? <span className="cell-todo"> {[words, grammar].filter(Boolean).join(' ')}</span> : null}
            {toCheck ? <span className="panel-muted"> to check: {toCheck}</span> : null}
          </li>
        ))}
      </ul>
      <div className="objective__words">
        {objective.add.map((word) => (
          <button
            key={word}
            type="button"
            className={removed.has(word) ? 'chip chip--removed' : 'chip'}
            aria-pressed={removed.has(word)}
            title={removed.has(word) ? 'Keep this word' : 'Remove this word'}
            onClick={() => toggle(word)}
          >
            {word}
          </button>
        ))}
      </div>
      <div className="filter-bar">
        <label htmlFor={inputId}>Add words</label>
        <input
          id={inputId}
          className="search-input"
          placeholder="水 人(ひと)"
          value={added}
          onChange={(e) => setAdded(e.target.value)}
        />
        <button type="button" className="chip" disabled={saving || (add.length === 0 && removed.size === 0)} onClick={save}>
          {saving ? 'Saving…' : `Save (+${add.length} −${removed.size})`}
        </button>
      </div>
      {errors.map((error) => (
        <p key={error} className="panel-error">
          {error}
        </p>
      ))}
    </article>
  );
}

/** Everything that a person reviews in the new word list, from the reports of the build. */
export default function WordList() {
  const [saves, setSaves] = useState(0);
  const state = useApi<WordListResponse>(`/api/curriculum/word-list?saves=${saves}`);

  if (state.status === 'loading') return <p className="panel-muted">Loading the word list…</p>;
  if (state.status === 'error') return <p className="panel-error">Failed to load the word list: {state.error}</p>;

  const { tables, gate, markCounts, starter, objectives } = state.data;
  const byId = new Map(tables.map((table) => [table.id, table]));
  const named = new Set([...LAYER_TABLES, ...SECTIONS.flatMap((section) => section.tables)]);
  const sections = [...SECTIONS, { title: 'Other tables', tables: tables.map((t) => t.id).filter((id) => !named.has(id)) }];
  const negative = byId.get('negative-cases');
  const types = CONTENT_TYPES.filter((type) => markCounts[type]);

  return (
    <div className="content-list">
      <section className="panel">
        <h2 className="dashboard-title">Word list</h2>
        <p className="dashboard-sub">The new word list, and what a person must still decide before a release.</p>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Release check</th>
                <th className="num">Open</th>
                <th>Examples</th>
              </tr>
            </thead>
            <tbody>
              {gate.map((row) => (
                <tr key={row.check}>
                  <td>{row.check}</td>
                  <td className={row.count > 0 ? 'num cell-todo' : 'num'}>{row.count.toLocaleString()}</td>
                  <td className="panel-muted">{row.examples.slice(0, 2).join('; ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel">
        <h3 className="panel-title">Marks</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Mark</th>
                {types.map((type) => (
                  <th key={type} className="num">
                    {CONTENT_TYPE_LABELS[type]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {Object.entries(MARK_LABELS).map(([mark, label]) => (
                <tr key={mark}>
                  <td>{label}</td>
                  {types.map((type) => (
                    <td key={type} className="num">
                      {(markCounts[type][mark] ?? 0).toLocaleString()}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel">
        <h3 className="panel-title">Beginner layer</h3>
        {saves > 0 ? (
          <p className="save-notice" role="status">
            Saved. The results on this page are from the last build. Run <code>{REBUILD}</code> and the steps after it, then load
            this page again.
          </p>
        ) : null}
        <p>Starter words, in order:</p>
        <ol className="starter-words">
          {starter.map((word) => (
            <li key={word}>{word}</li>
          ))}
        </ol>
        <p className="panel-muted">
          The chips are the words that you add to an objective by hand. Click a chip to remove its word. The words of the
          sentences and of the groups come on their own.
        </p>
        {objectives.map((objective) => (
          <ObjectiveCard
            key={`${objective.id}:${objective.add.join()}`}
            objective={objective}
            sentences={byId.get('beginner-sentences')}
            onSaved={() => setSaves((n) => n + 1)}
          />
        ))}
        {negative ? <ReportTableView table={negative} /> : null}
      </section>

      {sections.map((section) => (
        <section key={section.title} className="panel">
          <h3 className="panel-title">{section.title}</h3>
          {section.tables.map((id) => {
            const table = byId.get(id);
            return table ? (
              <ReportTableView key={id} table={table} />
            ) : (
              <p key={id} className="panel-error">
                The table “{id}” is not in the reports. Run reports/coverage.py and reports/content_marks.py.
              </p>
            );
          })}
        </section>
      ))}
    </div>
  );
}
