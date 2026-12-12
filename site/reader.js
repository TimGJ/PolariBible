const filter = document.querySelector(".book-filter");

if (filter) {
  const query = filter.querySelector("input");
  const status = filter.querySelector(".filter-status");
  const groups = [...document.querySelectorAll(".book-group")];
  const normalise = (text) => text.toLocaleLowerCase().replace(/[\s-]+/g, "");

  filter.hidden = false;
  query.addEventListener("input", () => {
    const term = normalise(query.value);
    let matches = 0;

    for (const group of groups) {
      let groupMatches = 0;
      for (const item of group.querySelectorAll("li")) {
        item.hidden = !normalise(item.textContent).includes(term);
        groupMatches += Number(!item.hidden);
      }
      group.hidden = groupMatches === 0;
      matches += groupMatches;
    }

    status.textContent = matches ? "" : "No books match your search.";
  });
}
