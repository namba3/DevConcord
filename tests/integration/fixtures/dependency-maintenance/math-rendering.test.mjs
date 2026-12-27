import assert from "node:assert/strict";
import test from "node:test";
import { micromark } from "micromark";
import { math, mathHtml } from "micromark-extension-math";

// Exercise the specific transitive contract affected by the temporary KaTeX
// security override, separately from linting the project's Markdown sources.
test("inline and block math render through the upgraded transitive library", () => {
  const rendered = micromark("Inline $x^2$ and block:\n\n$$\n\\frac{1}{2}\n$$\n", {
    extensions: [math()],
    htmlExtensions: [mathHtml()],
  });
  assert.match(rendered, /class="katex"/);
  assert.match(rendered, /class="katex-display"/);
  assert.doesNotMatch(rendered, /katex-error/);
});
