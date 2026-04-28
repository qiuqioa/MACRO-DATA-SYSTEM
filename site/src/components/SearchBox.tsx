interface SearchBoxProps {
  value: string;
  placeholder?: string;
  onChange: (value: string) => void;
}

export function SearchBox({ value, placeholder, onChange }: SearchBoxProps) {
  return (
    <input
      className="search-box"
      type="search"
      value={value}
      placeholder={placeholder ?? "输入关键词搜索"}
      onChange={(event) => onChange(event.target.value)}
    />
  );
}
