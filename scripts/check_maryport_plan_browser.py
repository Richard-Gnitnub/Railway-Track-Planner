"""Exercise the published Maryport R13 viewer in headless Chrome or Chromium."""

import argparse
import re
import subprocess
import tempfile
from html import unescape
from pathlib import Path

PLAN = Path(__file__).resolve().parents[1] / "playbook/assets/maryport-r13-plan.html"
PROBE = """
<script>
(async () => {
  function check(ok, reason) {
    if (!ok) throw new Error(reason);
  }
  function visible(selector) {
    const node = document.querySelector(selector);
    check(node?.checkVisibility({checkVisibilityCSS: true, checkOpacity: true}), "Missing " + selector);
    return node;
  }
  async function choose(id, heading, coords) {
    const changed = new Promise(done => window.addEventListener("hashchange", done, {once: true}));
    if (coords) {
      const matrix = visible("#geometry").getScreenCTM();
      const point = new DOMPoint(...coords).matrixTransform(matrix);
      const target = document.elementFromPoint(point.x, point.y);
      const options = {bubbles: true, isPrimary: true, clientX: point.x, clientY: point.y};
      target.dispatchEvent(new PointerEvent("pointerdown", options));
      target.dispatchEvent(new PointerEvent("pointerup", options));
    } else {
      visible(`#index section:not([hidden]) button[data-pick="${id}"]`).click();
    }
    check(location.hash === "#" + id, "Click failed to select " + id);
    await changed;
    check(visible("#record h2").innerText === heading, "Wrong details for " + id);
  }
  visible('#annotations [data-pick="UP"] text');
  visible("#labels").click();
  check(!document.querySelector("#annotations text"), "Labels still present");

  // Query the rendered surface at each accepted east straight. Direct dispatch
  // to the path would hide broken SVG hit testing or an overlapping neighbour.
  await choose("UP", "Up main", [2570, 1670]);
  await choose("DOWN", "Down main", [2622.5, 1670]);

  // At phone width the XO1-UP marker can obscure XO3, and T2 touches XO2-DOWN.
  visible("#plan").style.width = "300px";
  visible("#turnouts").click();
  await choose("T2", "T2", [389, 2780]);
  visible("#roads").click();
  await choose("XO3", "Workington goods crossover XO3", [1144, 265]);
  visible("#labels").click();
  await choose("XO3-UP", "XO3-UP");
  visible('#annotations [data-pick="XO3-UP"] text');
  await choose("XO3", "Workington goods crossover XO3");
  await choose("xo3-link", "Crossover connector");
  check(visible("#record .measurement").innerText.includes("652.2 mm"), "Wrong XO3 radius");
  check(visible('#annotations [data-pick="xo3-link"] text').textContent.includes("652.2"),
        "Wrong XO3 radius label");
  document.body.dataset.planCheck = "PASS";
})().catch(error => { document.body.dataset.planCheck = String(error); });
</script>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("browser", nargs="?", default="google-chrome")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        page = Path(directory) / PLAN.name
        page.write_text(
            PLAN.read_text(encoding="utf-8").replace("</body>", PROBE + "</body>"), encoding="utf-8"
        )
        result = subprocess.run(
            [
                args.browser,
                "--headless",
                "--no-first-run",
                f"--user-data-dir={directory}/profile",
                "--window-size=1400,1200",
                "--virtual-time-budget=2000",
                "--dump-dom",
                page.as_uri(),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    marker = re.search(r'data-plan-check="([^"]+)"', result.stdout)
    if result.returncode or not marker:
        raise SystemExit(f"Maryport browser check did not complete. {result.stderr[-1000:]}")
    if marker[1] != "PASS":
        raise SystemExit(f"Maryport browser check failed. {unescape(marker[1])}")
    print("PASS Maryport R13 browser check (track clicks, labels, turnout and radius)")


if __name__ == "__main__":
    main()
