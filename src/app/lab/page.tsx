import { notFound } from "next/navigation";
import Lab from "./Lab";
/** Render bench used by the asset tools. Not part of the released game. */
export default function Page() { if (process.env.NODE_ENV === "production") notFound(); return <Lab />; }
