// rehype plugin of the web edition (hand-written, not template-owned; registered after rehype-wrap-tables).
// For every <figure class="paper-table"> it
//   1. makes the .table-scroll wrapper a keyboard-reachable named region (tabindex 0, role region, aria-label
//      "Table 5.3, scrollable"; a table the paper does not number is named from its caption: "Table: Mechanism
//      matrix, scrollable"), so a table that scrolls sideways can be scrolled without a mouse;
//   2. turns a first column that is bold in every body row into row headers (<th scope="row">), and gives the
//      header cells scope="col", so a screen reader announces each data cell with its row and column.
// The table number is read from the caption the paper gave the table; none is invented.

const isEl = (n) => n && n.type === 'element';
// In MDX the <figure> and <figcaption> written as JSX are mdxJsx* nodes, not hast elements; the table markdown is hast.
const isJsx = (n, name) => n && /^mdxJsx(Flow|Text)Element$/.test(n.type) && n.name === name;
const jsxClass = (n) => {
  const a = (n.attributes || []).find((x) => x.type === 'mdxJsxAttribute' && x.name === 'className');
  return a && typeof a.value === 'string' ? a.value.split(/\s+/) : [];
};
const kids = (n) => (Array.isArray(n && n.children) ? n.children : []);
const cls = (n) => {
  const c = n && n.properties && n.properties.className;
  return Array.isArray(c) ? c.map(String) : c ? String(c).split(/\s+/) : [];
};
// The converter writes caption text as JSX string expressions ({"Axis A/B quadrants "}); read the string back.
const exprText = (v) => {
  try {
    const j = JSON.parse(String(v).trim());
    return typeof j === 'string' ? j : '';
  } catch {
    return '';
  }
};
const text = (n) =>
  n.type === 'text' ? n.value
    : n.type === 'mdxTextExpression' || n.type === 'mdxFlowExpression' ? exprText(n.value)
      : kids(n).map(text).join('');

function find(node, pred, out = []) {
  if (node && pred(node)) out.push(node);
  for (const k of kids(node)) find(k, pred, out);
  return out;
}

function tableLabel(figure) {
  const cap = find(figure, (n) => isJsx(n, 'figcaption') || (isEl(n) && n.tagName === 'figcaption'))[0];
  const raw = cap ? text(cap).replace(/\s+/g, ' ').trim() : '';
  const num = raw.match(/^(?:Table\s+)?(\d+\.\d+)\b/);
  if (num) return `Table ${num[1]}`;
  let t = raw.replace(/\[[^\]]*\]/g, '').replace(/\s*\([^)]*\)/g, '').replace(/^Table:\s*/, '').trim();
  t = t.split(/\.\s/)[0].replace(/[.\s]+$/, '');
  if (t.length > 80) t = t.slice(0, 80).replace(/\s+\S*$/, '');
  return t ? `Table: ${t}` : 'Table';
}

const onlyStrong = (cell) => {
  const parts = kids(cell).filter((c) => !(c.type === 'text' && !c.value.trim()));
  return parts.length === 1 && isEl(parts[0]) && parts[0].tagName === 'strong';
};

export default function rehypeWebEditionTables() {
  return (tree) => {
    for (const figure of find(tree, (n) => isJsx(n, 'figure') && jsxClass(n).includes('paper-table'))) {
      const label = tableLabel(figure);
      for (const wrap of find(figure, (n) => isEl(n) && n.tagName === 'div' && cls(n).includes('table-scroll'))) {
        wrap.properties = { ...wrap.properties, tabIndex: 0, role: 'region', ariaLabel: `${label}, scrollable` };
      }
      for (const table of find(figure, (n) => isEl(n) && n.tagName === 'table')) {
        for (const th of find(table, (n) => isEl(n) && n.tagName === 'th')) {
          th.properties = { ...th.properties, scope: 'col' };
        }
        const body = kids(table).find((n) => isEl(n) && n.tagName === 'tbody');
        const rows = kids(body).filter((n) => isEl(n) && n.tagName === 'tr');
        const firsts = rows.map((r) => kids(r).find((c) => isEl(c) && (c.tagName === 'td' || c.tagName === 'th')));
        if (rows.length && firsts.every((c) => c && c.tagName === 'td' && onlyStrong(c))) {
          for (const c of firsts) {
            c.tagName = 'th';
            c.properties = { ...c.properties, scope: 'row' };
          }
        }
      }
    }
  };
}
