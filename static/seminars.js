(function () {
  const RSS_URL = "https://samoa.dcs.gla.ac.uk/events/rest/Feed/rss/27";
  const SERIES_URL = "https://samoa.dcs.gla.ac.uk/events/series.jsp?series=27";

  const containers = document.querySelectorAll("[data-seminar-feed]");
  if (!containers.length) {
    return;
  }

  function textFromHtml(value) {
    const parsed = new DOMParser().parseFromString(value || "", "text/html");
    return (parsed.body.textContent || "").replace(/\s+/g, " ").trim();
  }

  function shorten(value, maxLength) {
    if (!value || value.length <= maxLength) {
      return value;
    }
    return value.slice(0, maxLength - 1).trimEnd() + "...";
  }

  function parseDescription(description) {
    const text = textFromHtml(description);
    const match = text.match(/^Starts at:\s*(.*?)\s*\/\s*Speaker:\s*(.*?)(?:\s*\/\s*Description:\s*(.*))?$/i);

    if (!match) {
      return {
        time: "",
        speaker: "",
        summary: shorten(text, 220)
      };
    }

    return {
      time: match[1] || "",
      speaker: match[2] || "",
      summary: shorten(match[3] || "", 220)
    };
  }

  function splitTitle(value) {
    const title = textFromHtml(value);
    const match = title.match(/^(.*?)\s+\(([^()]+)\)$/);

    return {
      title: match ? match[1] : title,
      speaker: match ? match[2] : ""
    };
  }

  function seminarFromItem(item) {
    const titleInfo = splitTitle(item.querySelector("title")?.textContent || "");
    const link = item.querySelector("link")?.textContent || SERIES_URL;
    const description = parseDescription(item.querySelector("description")?.textContent || "");

    return {
      title: titleInfo.title,
      speaker: description.speaker || titleInfo.speaker,
      time: description.time,
      summary: description.summary,
      link: link.trim()
    };
  }

  function createSeminarCard(seminar) {
    const article = document.createElement("article");
    article.className = "seminar-item";

    if (seminar.time) {
      const time = document.createElement("p");
      time.className = "seminar-time";
      time.textContent = seminar.time;
      article.append(time);
    }

    const heading = document.createElement("h3");
    const link = document.createElement("a");
    link.href = seminar.link;
    link.target = "_blank";
    link.rel = "noreferrer";
    link.textContent = seminar.title || "Systems Seminar";
    heading.append(link);
    article.append(heading);

    if (seminar.speaker) {
      const speaker = document.createElement("p");
      speaker.className = "seminar-speaker";
      speaker.textContent = seminar.speaker;
      article.append(speaker);
    }

    if (seminar.summary) {
      const summary = document.createElement("p");
      summary.className = "seminar-summary";
      summary.textContent = seminar.summary;
      article.append(summary);
    }

    return article;
  }

  function renderError(container) {
    container.innerHTML = "";
    const message = document.createElement("p");
    message.className = "seminar-state";
    message.textContent = "Upcoming seminars could not be loaded right now.";

    const link = document.createElement("a");
    link.href = SERIES_URL;
    link.target = "_blank";
    link.rel = "noreferrer";
    link.textContent = "View the seminar list on SAMOA";

    container.append(message, link);
  }

  function renderSeminars(container, seminars) {
    container.innerHTML = "";

    if (!seminars.length) {
      const message = document.createElement("p");
      message.className = "seminar-state";
      message.textContent = "No upcoming Systems Seminars are listed at the moment.";
      container.append(message);
      return;
    }

    seminars.forEach(function (seminar) {
      container.append(createSeminarCard(seminar));
    });
  }

  async function loadSeminars(container) {
    const limit = Number.parseInt(container.dataset.seminarLimit || "3", 10);
    container.setAttribute("aria-busy", "true");

    try {
      const response = await fetch(RSS_URL, {
        cache: "no-store",
        headers: {
          Accept: "application/rss+xml, application/xml, text/xml"
        }
      });

      if (!response.ok) {
        throw new Error("Feed returned " + response.status);
      }

      const xml = await response.text();
      const parsed = new DOMParser().parseFromString(xml, "application/xml");
      if (parsed.querySelector("parsererror")) {
        throw new Error("Feed XML could not be parsed");
      }

      const seminars = Array.from(parsed.querySelectorAll("item"))
        .slice(0, Number.isFinite(limit) ? limit : 3)
        .map(seminarFromItem);

      renderSeminars(container, seminars);
    } catch (error) {
      renderError(container);
    } finally {
      container.removeAttribute("aria-busy");
    }
  }

  containers.forEach(loadSeminars);
})();
