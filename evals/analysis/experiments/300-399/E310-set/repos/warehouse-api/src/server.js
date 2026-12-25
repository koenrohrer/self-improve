const http = require("node:http");
const stock = require("./routes/stock");
const picks = require("./routes/picks");

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  let body = "";
  for await (const chunk of req) body += chunk;
  const data = body ? JSON.parse(body) : null;

  let out;
  if (url.pathname.startsWith("/stock/")) out = stock(req.method, url, data);
  else if (url.pathname === "/picks") out = picks(req.method, url, data);
  else out = { status: 404, body: { error: "not found" } };

  console.log(req.method, req.url, out.status);
  res.writeHead(out.status, { "content-type": "application/json" });
  res.end(JSON.stringify(out.body));
});

server.listen(8070);
