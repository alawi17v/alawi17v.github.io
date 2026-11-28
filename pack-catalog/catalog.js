const filters = document.querySelector("#filters");
const search = document.querySelector("#search");
const kind = document.querySelector("#kind");
const noResults = document.querySelector("#no-results");
const sections = Array.from(document.querySelectorAll("[data-kind]"), (section) => ({
  element: section,
  packs: Array.from(section.querySelectorAll(".pack"), (pack) => ({
    element: pack,
    text: pack.textContent.toLowerCase(),
  })),
}));

function filterPacks() {
  const query = search.value.trim().toLowerCase();
  let anyVisible = false;

  for (const section of sections) {
    const matchesType = !kind.value || section.element.dataset.kind === kind.value;
    let sectionVisible = false;

    for (const pack of section.packs) {
      pack.element.hidden = !matchesType || !pack.text.includes(query);
      sectionVisible ||= !pack.element.hidden;
    }

    section.element.hidden = !sectionVisible;
    anyVisible ||= sectionVisible;
  }

  noResults.hidden = anyVisible;
}

search.addEventListener("input", filterPacks);
kind.addEventListener("change", filterPacks);
filterPacks();
filters.hidden = false;
