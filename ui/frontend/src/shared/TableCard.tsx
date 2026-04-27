import type { PanelRow, TableColumn } from "../contracts/shell";
import { TERMINAL_THEME } from "../contracts/theme";
import {
  cardStyle,
  cellTextStyle,
  sectionTitleStyle,
  tableCellStyle,
  tableHeaderCellStyle,
} from "./ui-primitives";

const tableCardScrollbarStyle = `
  .terminal-table-scroll::-webkit-scrollbar {
    width: 10px;
  }

  .terminal-table-scroll::-webkit-scrollbar-track {
    background: #0c1320;
    border-left: 1px solid #152036;
  }

  .terminal-table-scroll::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #22314d 0%, #182338 100%);
    border: 1px solid #2b3b59;
    border-radius: 999px;
  }

  .terminal-table-scroll::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #2b3d61 0%, #20304c 100%);
  }
`;

export function TableCard({
  title,
  columns,
  rows,
  variant = "default",
  bodyMaxHeight,
}: {
  title: string;
  columns: TableColumn[];
  rows: PanelRow[];
  variant?: "default" | "compactRail";
  bodyMaxHeight?: number;
}) {
  const isCompactRail = variant === "compactRail";

  return (
    <section
      style={{
        ...cardStyle(),
        padding: isCompactRail ? 6 : 6,
        display: "grid",
        gridTemplateRows: "auto 1fr",
        gap: isCompactRail ? 5 : 5,
        minWidth: 0,
      }}
    >
      <p
        style={{
          ...sectionTitleStyle(),
          fontSize: isCompactRail ? 9 : 9,
          letterSpacing: isCompactRail ? 0.8 : 0.8,
        }}
      >
        {title}
      </p>

      {bodyMaxHeight ? <style>{tableCardScrollbarStyle}</style> : null}

      <div
        className={bodyMaxHeight ? "terminal-table-scroll" : undefined}
        data-terminal-table-scroll={bodyMaxHeight ? "true" : undefined}
        style={{
          borderRadius: 8,
          overflowX: "hidden",
          overflowY: bodyMaxHeight ? "auto" : "hidden",
          maxHeight: bodyMaxHeight,
          scrollbarWidth: bodyMaxHeight ? "thin" : undefined,
          scrollbarColor: bodyMaxHeight ? "#24324f #0c1320" : undefined,
          border: `1px solid ${TERMINAL_THEME.shellBorder}`,
          background: TERMINAL_THEME.shellTableBackground,
          minWidth: 0,
          boxShadow: "inset 0 0 14px rgba(37,92,255,0.04)",
        }}
      >
        <table
          style={{
            width: "100%",
            borderCollapse: "collapse",
            minWidth: 0,
            tableLayout: "fixed",
          }}
        >
          <thead>
            <tr>
              {columns.map((column) => (
                <th
                  key={column.title}
                  style={{
                    ...tableHeaderCellStyle(column.width),
                    fontSize: isCompactRail ? 8.5 : 8.5,
                    padding: isCompactRail ? "5px 6px" : "5px 6px",
                  }}
                >
                  <span style={cellTextStyle()}>{column.title}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={`${row.c1}-${index}`}>
                <td
                  style={{
                    ...tableCellStyle(),
                    padding: isCompactRail ? "5px 6px" : "5px 6px",
                    fontSize: isCompactRail ? 9 : 9,
                  }}
                >
                  <span style={cellTextStyle()}>{row.c1}</span>
                </td>
                <td
                  style={{
                    ...tableCellStyle(row.tone),
                    padding: isCompactRail ? "5px 6px" : "5px 6px",
                    fontSize: isCompactRail ? 9 : 9,
                  }}
                >
                  <span style={cellTextStyle()}>{row.c2}</span>
                </td>
                {columns[2] ? (
                  <td
                    style={{
                      ...tableCellStyle(row.tone),
                      padding: isCompactRail ? "5px 6px" : "6px 7px",
                      fontSize: isCompactRail ? 9 : 10,
                    }}
                  >
                    <span style={cellTextStyle()}>{row.c3 ?? "—"}</span>
                  </td>
                ) : null}
                {columns[3] ? (
                  <td
                    style={{
                      ...tableCellStyle(row.tone),
                      padding: isCompactRail ? "5px 6px" : "6px 7px",
                      fontSize: isCompactRail ? 9 : 10,
                    }}
                  >
                    <span style={cellTextStyle()}>{row.c4 ?? "—"}</span>
                  </td>
                ) : null}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}