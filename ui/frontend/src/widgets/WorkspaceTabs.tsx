export type WorkspaceTab = {
  key: string;
  label: string;
};

export function WorkspaceTabs({
  tabs,
  activeKey,
  onSelect,
}: {
  tabs: WorkspaceTab[];
  activeKey: string;
  onSelect: (key: string) => void;
}) {
  return (
    <div
      style={{
        display: "flex",
        gap: 6,
        alignItems: "center",
        flexWrap: "wrap",
      }}
    >
      {tabs.map((tab) => {
        const isActive = tab.key === activeKey;
        return (
          <button
            key={tab.key}
            onClick={() => onSelect(tab.key)}
            style={{
              padding: "7px 10px",
              borderRadius: 8,
              border: `1px solid ${isActive ? "#4068b8" : "#22314c"}`,
              background: isActive
                ? "linear-gradient(180deg, rgba(34,46,78,1) 0%, rgba(24,35,60,1) 100%)"
                : "#0c1320",
              color: isActive ? "#ffffff" : "#cfd7e6",
              fontSize: 10,
              fontWeight: 700,
              cursor: "pointer",
              boxShadow: isActive ? "0 0 12px rgba(87,128,255,0.18)" : "none",
            }}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}