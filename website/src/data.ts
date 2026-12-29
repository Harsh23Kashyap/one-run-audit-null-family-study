// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: { id: string; text: string; display_values: string[] }[];
  [key: string]: unknown;
}

export async function loadData(): Promise<StudyData> {
  const expected = document.querySelector<HTMLMetaElement>('meta[name="study-data-sha256"]')?.content;
  if (!expected || !/^[a-f0-9]{64}$/.test(expected)) throw new Error("The release does not identify its saved data.");
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const bytes = await res.arrayBuffer();
  const digest = [...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))].map(value => value.toString(16).padStart(2, "0")).join("");
  if (digest !== expected) throw new Error("Saved data does not match this release.");
  const data = JSON.parse(new TextDecoder().decode(bytes)) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims)) throw new Error("unexpected data shape");
  return data;
}
