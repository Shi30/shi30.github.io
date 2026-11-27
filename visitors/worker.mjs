const site = "https://shi30.github.io";
export default {
  async fetch(request, env) {
    if (request.headers.get("Origin") !== site) return new Response("Forbidden", {status:403});
    const headers = {"Access-Control-Allow-Origin":site,"Cache-Control":"no-store","Vary":"Origin"};
    if (request.method === "POST") {
      const id = await request.text();
      if (!/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(id))
        return new Response("Invalid browser ID", {status:400,headers});
      const code = request.cf?.country;
      const country = /^[A-Z]{2}$/.test(code || "") ? code : "ZZ";
      await env.DB.prepare("INSERT OR IGNORE INTO readers (id,country) VALUES (?,?)").bind(id,country).run();
    } else if (request.method !== "GET") return new Response("Method unsupported",{status:405,headers});
    const {results} = await env.DB.prepare("SELECT country, COUNT(*) AS count FROM readers GROUP BY country ORDER BY count DESC, country").all();
    return Response.json({countries:results},{headers});
  }
};
