# Glasgow PLI website

[Public site](https://glasgowpli.github.io/)  · [Deployment workflow](.github/workflows/hugo.yaml)

## Where to edit

For most updates, open the relevant Markdown file on GitHub, select the pencil icon and copy an existing entry in the same list. Change the values and give the new entry its own `id`. Keep the indentation and the surrounding `---` lines. Open a pull request to check the changes before merging into `main`.

| Task | File | How to update it |
| --- | --- | --- |
| Add a member or record a departure | [people.md](content/people.md) | Edit the `members` list. Order within each group follows the file. |
| Add a paper | [publications/2026.md](content/publications/2026.md) | Insert an entry under `papers` in the publication year. Put the most recent entry first. |
| Announce an event | [news/2026.md](content/news/2026.md) | Add an entry under `items` in the event year. Hugo sorts the items by date. |
| Update a teaching topic | [teaching.md](content/teaching.md) | Edit or reorder the `topics` list. |
| Add a research project | [projects/](content/projects/) | Create one file per project. A smaller positive `weight` places it earlier. |
| Change the homepage | [_index.md](content/_index.md) | Edit the heading, introduction or research summary. |
| Update enquiries | [join-us.md](content/join-us.md) | Edit the guidance. The contact details come from [people.md](content/people.md). |
| Update seminars | [seminars.md](content/seminars.md) | Edit the introduction or calendar links. The University provides the event feed. |

The homepage shows the first three papers, news items and projects from their respective lists. An annual filename such as `2026.md` supplies the year. The section’s `_index.md` holds its introduction and Hugo settings. Leave the `cascade` block in place so annual files feed the archive without creating extra pages.

## Common edits

### Change a member’s status

In [people.md](content/people.md), change `status: current` to `status: former` and update `role` to describe the former position. The member moves to Former members automatically. Use `graduate` for a graduate listed alongside researchers and students. Keep the existing `id` so bookmarks continue to work.

The `contact` field at the top identifies the current member who receives enquiries. To change the contact, set it to another current member’s `id` and check that their email is present.

For a new member, copy one list entry. Include `id`, `name`, `status`, `role`, `initials` and `interests`. Optional fields are `email`, `homepage`, `profile_label`, `scholar`, `github` and `image`. For a local portrait, place the image in `static/assets/people/` and use a path such as `/assets/people/name.jpg`. Initials appear when no portrait is supplied.

### Add a paper or news item

Copy the appropriate block under the existing list heading. Use a unique, stable identifier made up of lower-case letters, digits and hyphens. The examples below are drafts. Replace the example text and remove `draft: true` to publish the entry.

**Paper** under `papers` in `content/publications/2026.md`

```yaml
  - id: 2026-paper
    title: "Published title"
    authors: "Authors in publication order"
    venue: "ISMM"
    venue_full: "ACM SIGPLAN International Symposium on Memory Management"
    paper_url: "https://eprints.gla.ac.uk/"
    draft: true
```

Use the individual repository record for `paper_url`. The title links to the first available value among `paper_url`, `doi` and `pdf`. Enter a DOI as a bare identifier. Optional PDF, DOI and GitHub links appear alongside the citation when supplied.

**News** under `items` in `content/news/2026.md`

```yaml
  - id: 2026-example-talk
    date: "2026-06-16"
    title: "Talk title"
    summary: "Describe the event and name the people involved."
    news_url: "/seminars/"
    draft: true
```

Use a quoted date in the same year as the filename. Future items appear on the first build on or after their date. Omit `news_url` to link the homepage headline to the entry in the news archive.

### Start a new year or project

When a year is missing, create its file once. These commands use the [draft templates](archetypes/). On GitHub, you can instead copy the previous year’s file, keep the list heading and replace the entries.

```sh
hugo new content publications/2027.md
hugo new content news/2027.md
hugo new content projects/project-name.md
```

For a new project, fill in the title, dates, project URL, weight and description. Give the file a short, descriptive name. When copying a project, remove any `aliases` belonging to the original.

## Preview, check and publish

Use Hugo Extended 0.160.0 to match GitHub Actions. The checks use Python 3.9 or later and its standard library. Network checks also use curl. Run the following commands from the repository root.

```sh
hugo server --buildDrafts
```

Open the URL printed by Hugo, usually [localhost:1313](http://localhost:1313/). The local server shows draft news and paper entries. The flag also previews whole draft pages, including projects. Future news remains hidden. Stop the preview with Ctrl+C.

```sh
python3 scripts/check.py
python3 scripts/check.py --external
```

The first command builds a clean production copy in a temporary directory. It checks required fields, redirects, internal links, identifiers, the enquiry address, list counts and homepage ordering. The second also checks external URLs. Review the destination and factual content of each new link.

Pull requests run the build checks without deploying. A push to `main`, a manual run or the scheduled build at 06:17 UTC refreshes seminars, checks the site and deploys to GitHub Pages. Check the Actions result and the affected public page after merging.

## Maintenance notes

- Run `python3 scripts/seminars.py` before starting the preview to refresh the [Systems seminar feed](https://samoa.dcs.gla.ac.uk/events/rest/Feed/rss/27). If the feed is unavailable, the calendar links remain visible. The generated `data/seminars.json` and `public/` directory stay out of version control.
- [Legacy redirects](content/_content.gotmpl) preserve links to the former individual pages. New entries need no redirect. If an existing identifier changes, update any matching redirect and check the resulting link.
- [Layouts](layouts/) control the pages and [styles.css](static/styles.css) controls typography and layout. The [lab mark](static/favicon.svg) depicts Haskell’s bind operator (`>>=`). The campus illustration is AI-generated.
