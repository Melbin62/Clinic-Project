"use client";
import { useState } from "react";
import { errorText } from "@/lib/errors";
import { downloadDocument } from "../api";
import { useDocuments, useUpload } from "../hooks";

export default function Documents({ patientId }: { patientId: number }) {
  const documents = useDocuments(patientId);
  const upload = useUpload();
  const [type, setType] = useState("lab_report");

  return (
    <div className="space-y-2 text-sm">
      <ul>
        {documents.data?.map((d) => (
          <li key={d.id}>
            <button className="underline" onClick={() => downloadDocument(d.id)}>
              {d.document_type.replace("_", " ")} ({d.created_at.slice(0, 10)})
            </button>
          </li>
        ))}
      </ul>
      <select className="rounded border bg-transparent p-2" value={type} onChange={(e) => setType(e.target.value)}>
        <option value="lab_report" className="text-black">Lab report</option>
        <option value="scan" className="text-black">Scan</option>
        <option value="other" className="text-black">Other</option>
      </select>{" "}
      <input type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => {
        const file = e.target.files?.[0];
        if (file) upload.mutate({ patientId, file, type });
        e.target.value = "";
      }} />
      {upload.isError && <p className="text-red-500">{errorText(upload.error)}</p>}
    </div>
  );
}