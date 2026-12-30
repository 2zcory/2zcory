import * as fs from "node:fs";
import * as path from "node:path";
import { fetchGithubUserContributionHtml } from "../_snk/packages/github-user-contribution/fetchContributionHtml";
import { cellsToGrid } from "../_snk/packages/generate-snake-animation/cellsToGrid";
import { parseOutputsOption } from "../_snk/packages/generate-snake-animation/outputsOptions";
import { getBestRoute } from "../_snk/packages/solver/getBestRoute";
import { getPathToPose } from "../_snk/packages/solver/getPathToPose";
import { createSvg } from "../_snk/packages/svg-creator";
import { snake4 } from "../_snk/packages/types/__fixtures__/snake";

const userName = process.env.GITHUB_USER || "2zcory";
const outDir = path.resolve(process.env.OUT_DIR || "dist");

const outputsRaw = [
  "github-contribution-grid-snake.svg?palette=github-light&color_snake=#D93829&color_dots=#EFE9DC,#D1E9DB,#7BC9A4,#2E9B6C,#168052",
  "github-contribution-grid-snake-dark.svg?palette=github-dark&color_snake=#a8ff53&color_dots=#181B21,#11382B,#16654A,#22A06B,#34D399",
];

const main = async () => {
  const rawCells = await fetchGithubUserContributionHtml(userName);
  rawCells.sort((a, b) => a.date.localeCompare(b.date));

  const origin = new Date(`${rawCells[0].date}T00:00:00Z`);
  origin.setUTCDate(origin.getUTCDate() - origin.getUTCDay());
  const cells = rawCells.map(({ date, level }) => {
    const d = new Date(`${date}T00:00:00Z`);
    const days = Math.round((d.getTime() - origin.getTime()) / 86_400_000);
    return {
      x: Math.floor(days / 7),
      y: d.getUTCDay(),
      date,
      level,
    };
  });

  const activeCount = cells.filter((c) => c.level > 0).length;
  console.log(`Fetched ${cells.length} days (${activeCount} active days incl. private) for ${userName}`);

  const grid = cellsToGrid(cells);
  const chain = getBestRoute(grid, snake4);
  if (!chain) throw new Error("Failed to compute snake route");
  const pose = getPathToPose(chain.slice(-1)[0], snake4);
  if (pose) chain.push(...pose);

  const outputs = parseOutputsOption(outputsRaw);
  fs.mkdirSync(outDir, { recursive: true });

  for (const out of outputs) {
    if (!out?.filename) continue;
    const svg = await createSvg(grid, cells, chain, out.drawOptions, out.animationOptions);
    const dest = path.join(outDir, out.filename);
    fs.writeFileSync(dest, svg, "utf-8");
    console.log(`Wrote ${dest} (${svg.length} bytes)`);
  }
};

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
