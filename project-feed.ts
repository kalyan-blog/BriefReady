import { createHmac, timingSafeEqual } from "node:crypto";
import { createRealtime, rawSql } from "@neon/realtime/server";

// Only FastAPI can authorize a subscription. Never accept arbitrary SQL or a client-supplied owner.
export default async function projectFeed(request: Request): Promise<Response> {
  const secret = process.env.NEON_REALTIME_SECRET;
  const database = process.env.DATABASE_URL;
  if (!secret || !database) return new Response(null, { status: 503 });
  if (request.method !== "POST") return new Response(null, { status: 405 });
  const assertion = request.headers.get("X-BriefReady-Feed") ?? "";
  const [owner, session, timestamp, proof] = assertion.split(".");
  if (!/^[a-f0-9-]{36}\.[a-f0-9-]{36}\.\d{10}\.[a-f0-9]{64}$/.test(assertion) ||
      Math.abs(Date.now()/1000 - Number(timestamp)) > 45) return new Response(null, { status: 401 });
  const expected = createHmac("sha256",secret).update(`briefready:feed:${owner}.${session}.${timestamp}`).digest();
  if (!timingSafeEqual(expected, Buffer.from(proof,"hex"))) return new Response(null,{status:401});
  const realtime = createRealtime({secret, db:decodeURIComponent(new URL(database).pathname.slice(1))});
  const query = rawSql<{id:string; revision:number}>(
    `SELECT p.id, p.revision FROM projects p
     JOIN login_sessions s ON s.user_id = p.user_id
     WHERE p.user_id = $1 AND s.id = $2 AND s.revoked = false ORDER BY p.id`,
    [owner, session]
  );
  return Response.json(await realtime.seal({query}),{headers:{"Cache-Control":"no-store"}});
}
