"use client";
import { saveFile, useList, useSend } from "@/features/portal/hooks";
import { errorText } from "@/lib/errors";

type Visit = { id: number; doctor_name: string; diagnosis: string; advice: string;
  follow_up_date: string | null; created_at: string };
type Doc = { id: number; document_type: string; created_at: string };

export default function RecordsPage() {
  const visits = useList<Visit>("/me/visits/");
  const documents = useList<Doc>("/me/documents/");
  const upload = useSend();

  function onFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) {
      const body = new FormData();
      body.append("file", file);
      body.append("document_type", "other");
      upload.mutate({ url: "/me/documents/", body });
    }
    e.target.value = "";
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Records</h1>
      {visits.isError && <p className="text-red-500">{errorText(visits.error)}</p>}
      {visits.data?.map((v) => (
        <div key={v.id} className="rounded border p-4 text-sm">
          <p className="font-semibold">{v.created_at.slice(0, 10)}, {v.doctor_name}</p>
          <p>Diagnosis: {v.diagnosis}</p>
          {v.advice && <p>Advice: {v.advice}</p>}
          {v.follow_up_date && <p>Follow-up: {v.follow_up_date}</p>}
        </div>
      ))}
      <h2 className="text-lg font-semibold">Documents</h2>
      <ul className="text-sm">
        {documents.data?.map((d) => (
          <li key={d.id}>
            <button className="underline" onClick={() => saveFile(`/me/documents/${d.id}/`, `document-${d.id}`)}>
              {d.document_type.replace("_", " ")} ({d.created_at.slice(0, 10)})
            </button>
          </li>
        ))}
      </ul>
      <label className="block text-sm">Upload a PDF, JPG or PNG (up to 5 MB){" "}
        <input type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={onFile} />
      </label>
      {upload.isError && <p className="text-sm text-red-500">{errorText(upload.error)}</p>}
    </div>
  );
}