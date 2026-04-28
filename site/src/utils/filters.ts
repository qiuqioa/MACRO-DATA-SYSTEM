export function includesKeyword(value: unknown, keyword: string): boolean {
  if (!keyword.trim()) {
    return true;
  }
  return String(value ?? "").toLowerCase().includes(keyword.trim().toLowerCase());
}

export function uniqueValues<T>(values: T[]): T[] {
  return Array.from(new Set(values.filter((value) => value !== undefined && value !== null && value !== "")));
}

export function parseTags(value: unknown): string[] {
  if (Array.isArray(value)) {
    return value.map((item) => String(item));
  }
  if (typeof value === "string" && value.trim()) {
    return value.split(/[;,|]/).map((item) => item.trim()).filter(Boolean);
  }
  return [];
}
