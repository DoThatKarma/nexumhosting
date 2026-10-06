// Markdown-for-Agents content negotiation (nexumhosting.net)
// Requests with Accept: text/markdown get the generated .md sibling;
// browsers keep HTML. Vary: Accept so caches split correctly.
export default {
  async fetch(request, env) {
    const accept = request.headers.get("Accept") || "";
    const url = new URL(request.url);
    if (accept.includes("text/markdown")) {
      const path = decodeURIComponent(url.pathname);
      // Mirror Pages pretty-URL resolution: / -> index.html, /agent -> agent.html, /x.html -> /x.html
      let assetPath;
      if (path.endsWith("/")) {
        assetPath = path + "index.html";
      } else if (path.endsWith(".html")) {
        assetPath = path;
      } else {
        assetPath = path + ".html";
      }
      const mdPath = assetPath.replace(/\.html$/, ".md");
      const mdRes = await env.ASSETS.fetch(new Request(new URL(mdPath, url.origin), request));
      if (mdRes.status === 200) {
        const body = await mdRes.text();
        const headers = new Headers(mdRes.headers);
        headers.set("Content-Type", "text/markdown; charset=utf-8");
        headers.set("x-markdown-tokens", String(Math.round(body.length / 4)));
        headers.set("Vary", "Accept");
        return new Response(body, { status: 200, headers });
      }
    }
    const res = await env.ASSETS.fetch(request);
    const headers = new Headers(res.headers);
    if (headers.has("Content-Type") && headers.get("Content-Type").startsWith("text/html")) {
      headers.set("Vary", "Accept");
      return new Response(res.body, { status: res.status, headers });
    }
    return res;
  },
};
