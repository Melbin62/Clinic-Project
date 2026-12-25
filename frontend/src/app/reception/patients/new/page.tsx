"use client";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useCreatePatient } from "@/features/patients/hooks";
import { errorText } from "@/lib/errors";

const TITLES = ["Mr", "Mrs", "Ms", "Master", "Dr", "Baby", "Baby of"];
const MARITAL = ["single", "married", "divorced", "widowed", "other"];
const ID_TYPES = [["aadhaar", "Aadhaar"], ["passport", "Passport"], ["voter_id", "Voter ID"], ["driving_license", "Driving licence"], ["other", "Other"]];
const input = "w-full rounded border bg-transparent p-2";

const empty = {
  title: "Mr", first_name: "", last_name: "", marital_status: "single", gender: "male",
  date_of_birth: "", age_years: "", phone: "", email: "", address: "", pin_code: "",
  state: "", city: "", locality: "", national_id_type: "", national_id_number: "", consent: false,
};

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return <label className="block text-sm"><span className="mb-1 block">{label}</span>{children}</label>;
}

export default function NewPatientPage() {
  const router = useRouter();
  const create = useCreatePatient();
  const [f, setF] = useState(empty);
  const [created, setCreated] = useState("");

  const set = (key: keyof typeof empty) =>
    (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
      setF({ ...f, [key]: e.target.value });

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    setCreated("");
    const { date_of_birth, age_years, ...rest } = f;
    create.mutate(
      { ...rest, ...(date_of_birth ? { date_of_birth } : { age_years: Number(age_years) }) },
      {
        onSuccess: (p) => {
          setCreated(`Patient registered. ID: ${p.patient_code}`);
          setF(empty);
        },
      }
    );
  }

  return (
    <div className="max-w-3xl space-y-4">
      <h1 className="text-2xl font-bold">Register patient</h1>
      {created && (
        <p className="rounded border border-green-600 p-3 text-sm">
          {created}{" "}
          <button className="underline" onClick={() => router.push("/reception/patients")}>View patients</button>
        </p>
      )}

      <form onSubmit={onSubmit} className="grid gap-4 md:grid-cols-2">
        <Field label="Title *">
          <select className={input} value={f.title} onChange={set("title")}>
            {TITLES.map((t) => <option key={t} className="text-black">{t}</option>)}
          </select>
        </Field>
        <Field label="Gender *">
          <select className={input} value={f.gender} onChange={set("gender")}>
            {["male", "female", "other"].map((g) => <option key={g} value={g} className="text-black capitalize">{g}</option>)}
          </select>
        </Field>
        <Field label="First name *"><input className={input} value={f.first_name} onChange={set("first_name")} required /></Field>
        <Field label="Last name *"><input className={input} value={f.last_name} onChange={set("last_name")} required /></Field>
        <Field label="Marital status *">
          <select className={input} value={f.marital_status} onChange={set("marital_status")}>
            {MARITAL.map((m) => <option key={m} value={m} className="text-black capitalize">{m}</option>)}
          </select>
        </Field>
        <Field label="Mobile number *"><input className={input} value={f.phone} onChange={set("phone")} required /></Field>
        <Field label="Date of birth"><input className={input} type="date" value={f.date_of_birth} onChange={set("date_of_birth")} /></Field>
        <Field label="Age in years (if date of birth is unknown)">
          <input className={input} type="number" min="0" max="130" value={f.age_years} onChange={set("age_years")}
            required={!f.date_of_birth} disabled={!!f.date_of_birth} />
        </Field>
        <Field label="Email"><input className={input} type="email" value={f.email} onChange={set("email")} /></Field>
        <div />
        <div className="md:col-span-2">
          <Field label="Address *"><textarea className={input} rows={2} value={f.address} onChange={set("address")} required /></Field>
        </div>
        <Field label="Pin code *"><input className={input} value={f.pin_code} onChange={set("pin_code")} required /></Field>
        <Field label="State *"><input className={input} value={f.state} onChange={set("state")} required /></Field>
        <Field label="City *"><input className={input} value={f.city} onChange={set("city")} required /></Field>
        <Field label="Locality *"><input className={input} value={f.locality} onChange={set("locality")} required /></Field>
        <Field label="National ID type">
          <select className={input} value={f.national_id_type} onChange={set("national_id_type")}>
            <option value="" className="text-black">None</option>
            {ID_TYPES.map(([v, l]) => <option key={v} value={v} className="text-black">{l}</option>)}
          </select>
        </Field>
        <Field label="National ID number (only the last 4 digits are saved)">
          <input className={input} value={f.national_id_number} onChange={set("national_id_number")} />
        </Field>

        <label className="flex items-center gap-2 text-sm md:col-span-2">
          <input type="checkbox" checked={f.consent} onChange={(e) => setF({ ...f, consent: e.target.checked })} required />
          The patient has read and agrees to the terms and consents to storing their data.
        </label>

        {create.isError && <p className="text-sm text-red-500 md:col-span-2">{errorText(create.error)}</p>}
        <button className="rounded bg-blue-600 p-2 text-white disabled:opacity-50 md:col-span-2" disabled={create.isPending}>
          {create.isPending ? "Saving..." : "Register patient"}
        </button>
      </form>
    </div>
  );
}