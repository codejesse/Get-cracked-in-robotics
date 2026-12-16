const HTML = __HTML__;
const SCHEMA = [
 "CREATE TABLE IF NOT EXISTS members(id TEXT PRIMARY KEY,name TEXT,token TEXT UNIQUE,created INTEGER)",
 "CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT)",
 "CREATE TABLE IF NOT EXISTS ticks(member TEXT,day TEXT,item TEXT,at INTEGER,proof TEXT,PRIMARY KEY(member,day,item))",
 "CREATE TABLE IF NOT EXISTS edits(id TEXT PRIMARY KEY,data TEXT,by TEXT,at INTEGER)",
 "CREATE TABLE IF NOT EXISTS scores(member TEXT,week INTEGER,data TEXT,at INTEGER,PRIMARY KEY(member,week))"
];
let ready = false;
const j = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const rid = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => b.toString(16).padStart(2, "0")).join("");
const clean = (s, n) => String(s ?? "").slice(0, n);
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (!url.pathname.startsWith("/api/")) return new Response(HTML, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-cache" } });
    if (!env.DB) return j({ error: "Database not connected: add a D1 binding named DB." }, 500);
    if (!ready) { await env.DB.batch(SCHEMA.map(s => env.DB.prepare(s))); ready = true; }
    const body = req.method === "POST" ? await req.json().catch(() => ({})) : {};
    if (url.pathname === "/api/join") {
      const name = clean(body.name, 40).trim(); if (!name) return j({ error: "Name needed" }, 400);
      const count = (await env.DB.prepare("SELECT COUNT(*) c FROM members").first()).c;
      let code = (await env.DB.prepare("SELECT v FROM meta WHERE k='join'").first())?.v;
      if (count > 0 && clean(body.code, 64) !== code) return j({ error: "Wrong or missing invite code. Ask a member for the invite link." }, 403);
      if (!code) { code = rid(6); await env.DB.prepare("INSERT INTO meta(k,v) VALUES('join',?)").bind(code).run(); }
      const id = rid(6), token = rid(24);
      await env.DB.prepare("INSERT INTO members(id,name,token,created) VALUES(?,?,?,?)").bind(id, name, token, Date.now()).run();
      return j({ token, id });
    }
    const tok = req.headers.get("x-token") || "";
    const me = tok && await env.DB.prepare("SELECT id,name FROM members WHERE token=?").bind(tok).first();
    if (!me) return j({ error: "Not a member" }, 401);
    const now = Date.now();
    if (url.pathname === "/api/state") {
      const [m, t, e, s, c, r] = await env.DB.batch([
        env.DB.prepare("SELECT id,name,created FROM members"),
        env.DB.prepare("SELECT member,day,item,at,proof FROM ticks"),
        env.DB.prepare("SELECT id,data,by,at FROM edits"),
        env.DB.prepare("SELECT member,week,data,at FROM scores"),
        env.DB.prepare("SELECT v FROM meta WHERE k='join'"),
        env.DB.prepare("SELECT v FROM meta WHERE k='repo'")]);
      return j({ me, members: m.results, ticks: t.results, edits: e.results.map(x => ({ ...x, data: JSON.parse(x.data) })), scores: s.results.map(x => ({ ...x, data: JSON.parse(x.data) })), invite: c.results[0]?.v, repo: r.results[0]?.v || "" });
    }
    if (url.pathname === "/api/tick") {
      const day = clean(body.day, 10), item = clean(body.item, 40);
      if (body.done) await env.DB.prepare("INSERT OR REPLACE INTO ticks(member,day,item,at,proof) VALUES(?,?,?,?,?)").bind(me.id, day, item, now, clean(body.proof, 300)).run();
      else await env.DB.prepare("DELETE FROM ticks WHERE member=? AND day=? AND item=?").bind(me.id, day, item).run();
      return j({ ok: true });
    }
    if (url.pathname === "/api/edit") {
      const id = clean(body.id, 40);
      if (body.data == null) await env.DB.prepare("DELETE FROM edits WHERE id=?").bind(id).run();
      else await env.DB.prepare("INSERT OR REPLACE INTO edits(id,data,by,at) VALUES(?,?,?,?)").bind(id, JSON.stringify(body.data).slice(0, 20000), me.name, now).run();
      return j({ ok: true });
    }
    if (url.pathname === "/api/score") {
      await env.DB.prepare("INSERT OR REPLACE INTO scores(member,week,data,at) VALUES(?,?,?,?)").bind(me.id, body.week | 0, JSON.stringify(body.data).slice(0, 4000), now).run();
      return j({ ok: true });
    }
    if (url.pathname === "/api/meta") {
      const repo = clean(body.repo, 200);
      if (repo && !/^https:\/\/github\.com\//.test(repo)) return j({ error: "Repo must be a github.com link" }, 400);
      await env.DB.prepare("INSERT OR REPLACE INTO meta(k,v) VALUES('repo',?)").bind(repo).run();
      return j({ ok: true });
    }
    if (url.pathname === "/api/rename") {
      await env.DB.prepare("UPDATE members SET name=? WHERE id=?").bind(clean(body.name, 40).trim() || me.name, me.id).run();
      return j({ ok: true });
    }
    return j({ error: "Not found" }, 404);
  }
};
