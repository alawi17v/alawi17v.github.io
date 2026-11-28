const base = "./pack-catalog/";
const search = document.querySelector("#search");
const filters = document.querySelector("fieldset");
const results = document.querySelector("#packs");
const status = document.querySelector("#status");
const labels = { datapacks: "Data pack", resourcepacks: "Resource pack" };
let packs = [];

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function makeCard(pack) {
  const card = element("article", "card");
  const image = element("img", "pack-icon");
  image.src = base + pack.icon;
  image.alt = "";
  image.width = 56;
  image.height = 56;
  image.loading = "lazy";

  const heading = element("div", "card-heading");
  const title = element("div");
  title.append(element("span", "kind " + pack.kind, labels[pack.kind]), element("h3", "", pack.name));
  heading.append(image, title);

  const download = element("a", "download", "↓ Download ZIP");
  download.href = base + pack.archive;
  download.download = "";
  download.setAttribute("aria-label", "Download " + pack.name + " " + labels[pack.kind].toLowerCase() + " ZIP");

  const size = pack.bytes >= 1048576
    ? (pack.bytes / 1048576).toFixed(1) + " MiB"
    : Math.max(1, Math.round(pack.bytes / 1024)) + " KiB";
  const actions = element("div", "actions");
  actions.append(download, element("span", "size", size));
  card.append(heading, element("p", "description", pack.description), actions);
  return card;
}

function render() {
  const kind = filters.querySelector(":checked").value;
  const query = search.value.trim().toLowerCase();
  const matches = packs.filter((pack) =>
    (kind === "all" || pack.kind === kind) &&
    (pack.name + " " + pack.description).toLowerCase().includes(query)
  );
  status.textContent = matches.length
    ? matches.length + (matches.length === 1 ? " pack" : " packs")
    : "No packs match your search.";
  results.replaceChildren(...matches.map(makeCard));
}

async function load() {
  try {
    const response = await fetch(base + "packs.json");
    if (!response.ok) throw new Error("Catalog request failed");
    packs = await response.json();
    packs.sort((a, b) => a.name.localeCompare(b.name, "en"));
    for (const kind of ["all", ...Object.keys(labels)]) {
      const count = kind === "all" ? packs.length : packs.filter((pack) => pack.kind === kind).length;
      document.getElementById(kind + "-count").textContent = count;
    }
    render();
    search.addEventListener("input", render);
    filters.addEventListener("change", render);
  } catch {
    status.textContent = "The pack catalog couldn’t load. Refresh the page to try again.";
  }
}

load();
