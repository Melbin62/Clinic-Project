// YYYY-MM-DD in the computer's local time
export const todayISO = () => new Date().toLocaleDateString("en-CA");
export const nowHM = () => new Date().toTimeString().slice(0, 5);
export const hm = (t: string | null) => (t ? t.slice(0, 5) : "-");