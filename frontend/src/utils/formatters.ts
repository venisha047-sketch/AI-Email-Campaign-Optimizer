export const formatPercent = (value: number): string => `${value.toFixed(1)}%`;

export const formatCompactNumber = (value: number): string =>
  new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 }).format(value);

export const formatDate = (value: string): string =>
  new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric" }).format(new Date(value));

export const formatHour = (hour: number): string => {
  const suffix = hour < 12 ? "AM" : "PM";
  const normalized = hour % 12 || 12;
  return `${normalized}${suffix}`;
};

