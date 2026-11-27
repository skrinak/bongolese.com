import { spawn } from "node:child_process";
import type { IncomingMessage, ServerResponse } from "node:http";
import type { Plugin } from "vite";

interface HandlerResult {
  statusCode: number;
  headers?: Record<string, string>;
  body: string;
}

function readBody(req: IncomingMessage): Promise<string> {
  return new Promise((resolve, reject) => {
    const chunks: Buffer[] = [];
    req.on("data", (chunk: Buffer) => chunks.push(chunk));
    req.on("end", () => { resolve(Buffer.concat(chunks).toString("utf8")); });
    req.on("error", reject);
  });
}

function invokeHandler(repoRoot: string, request: object): Promise<HandlerResult> {
  return new Promise((resolve, reject) => {
    const child = spawn("uv", ["run", "--project", "backend/lambda/g2p", "python", "-m", "g2p.local"], {
      cwd: repoRoot,
      stdio: ["pipe", "pipe", "pipe"],
    });
    let out = "";
    let err = "";
    child.stdout.on("data", (d: Buffer) => (out += d.toString("utf8")));
    child.stderr.on("data", (d: Buffer) => (err += d.toString("utf8")));
    child.on("error", reject);
    child.on("close", (code) => {
      if (code !== 0) {
        reject(new Error(`g2p handler exited ${String(code)}: ${err.trim()}`));
        return;
      }
      try {
        resolve(JSON.parse(out) as HandlerResult);
      } catch {
        reject(new Error(`g2p handler returned invalid JSON: ${out.slice(0, 200)}`));
      }
    });
    child.stdin.end(JSON.stringify(request));
  });
}

export function g2pDevRoute(repoRoot: string): Plugin {
  return {
    name: "bongolese-g2p-dev-route",
    configureServer(server) {
      server.middlewares.use("/api/g2p", (req: IncomingMessage, res: ServerResponse) => {
        const path = `/g2p${req.url === "/" ? "" : (req.url ?? "")}`;
        readBody(req)
          .then((body) => invokeHandler(repoRoot, { method: req.method ?? "GET", path, body }))
          .then((result) => {
            res.statusCode = result.statusCode;
            res.setHeader("Content-Type", "application/json");
            res.end(result.body);
          })
          .catch((error: unknown) => {
            res.statusCode = 502;
            res.setHeader("Content-Type", "application/json");
            res.end(JSON.stringify({ error: "engine_failed", message: error instanceof Error ? error.message : String(error) }));
          });
      });
    },
  };
}
