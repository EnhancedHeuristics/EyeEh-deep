import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { describe, it } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DEEP_JS_PATH = path.resolve(__dirname, "../../site/assets/js/deep.js");

await import(pathToFileURL(DEEP_JS_PATH).href);
const pure = globalThis.__EYEEH_DEEP_PURE__;

describe("deep.js pure helper exports", () => {
  it("exposes safeHttpUrl, csvCell, and buildCsv on globalThis.__EYEEH_DEEP_PURE__", () => {
    assert.equal(typeof pure, "object");
    assert.equal(typeof pure.safeHttpUrl, "function");
    assert.equal(typeof pure.csvCell, "function");
    assert.equal(typeof pure.buildCsv, "function");
  });
});

describe("safeHttpUrl security guard (D5)", () => {
  it("accepts valid explicit https:// and http:// URLs", () => {
    assert.equal(pure.safeHttpUrl("https://deep.eyeeh.ca/collections/"), "https://deep.eyeeh.ca/collections/");
    assert.equal(pure.safeHttpUrl("  http://archive.example.ca/item  "), "http://archive.example.ca/item");
  });

  it("rejects unsafe schemes, relative paths, protocol-relative URLs, credentials, and control chars", () => {
    assert.equal(pure.safeHttpUrl("javascript:alert(1)"), null);
    assert.equal(pure.safeHttpUrl("data:text/html,<script>alert(1)</script>"), null);
    assert.equal(pure.safeHttpUrl("file:///etc/passwd"), null);
    assert.equal(pure.safeHttpUrl("/relative/path"), null);
    assert.equal(pure.safeHttpUrl("//evil.example/payload"), null);
    assert.equal(pure.safeHttpUrl("https://user:pass@deep.eyeeh.ca/"), null);
    assert.equal(pure.safeHttpUrl("https://deep.eyeeh.ca/\nSet-Cookie: a=b"), null);
    assert.equal(pure.safeHttpUrl(""), null);
    assert.equal(pure.safeHttpUrl(null), null);
  });
});

describe("CSV export hardening (CWE-1236 & RFC 4180)", () => {
  it("neutralizes formula prefixes while preserving plain negative numbers", () => {
    assert.equal(pure.csvCell("=CMD()"), "'=CMD()");
    assert.equal(pure.csvCell("+1+1"), "'+1+1");
    assert.equal(pure.csvCell("-1+1"), "'-1+1");
    assert.equal(pure.csvCell("@SUM(A1)"), "'@SUM(A1)");
    assert.equal(pure.csvCell("\t=1"), "'\t=1");
    assert.equal(pure.csvCell(-42.5), "-42.5");
    assert.equal(pure.csvCell("-42.5"), "-42.5");
  });

  it("quotes commas, quotes, and newlines per RFC 4180 and builds complete CSV", () => {
    assert.equal(pure.csvCell('Toronto, "ON"'), '"Toronto, ""ON"""');
    const csv = pure.buildCsv([
      {
        id: "sample-3d",
        name: "=Toronto, Model",
        collection: "toronto-3d",
        jurisdiction: "ON",
        city: "Toronto",
        dimension: "3d-spatial",
        category: "digital-twins",
        access: "open",
        status: "active",
        open_source: true,
        license: "MIT",
        verification: { confidence: "high", method: "hands-on-tested" },
        last_verified: "2026-12-29",
        url: "https://deep.eyeeh.ca/",
        summary: "Test summary",
      },
    ]);
    assert.ok(csv.startsWith("id,name,collection,"));
    assert.ok(csv.includes('"\'=Toronto, Model"'));
  });
});

describe("Static Zero-XSS source guard on site/assets/js/deep.js (D5)", () => {
  it("contains zero forbidden DOM or code-execution sinks", () => {
    const src = fs.readFileSync(DEEP_JS_PATH, "utf8");
    const forbidden = [
      "innerHTML",
      "outerHTML",
      "insertAdjacentHTML",
      "document.write",
      "document.writeln",
      "createContextualFragment",
      "DOMParser",
    ];
    for (const sink of forbidden) {
      assert.equal(src.includes(sink), false, `Forbidden sink ${sink} found`);
    }
    assert.equal(/\beval\s*\(/.test(src), false);
    assert.equal(/\bnew\s+Function\b/.test(src), false);
  });
});
