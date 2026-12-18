# golang-migrate getting started: before and after

[golang-migrate](https://github.com/golang-migrate/migrate) is a widely used database migration tool for Go, with a CLI and a library. Its getting-started page is 53 lines. It names the right ideas, but it skips installation, uses placeholders instead of a working example, and mixes team warnings into the first steps.

My rewrite turns it into a 10-minute walkthrough that a new user can copy, paste and run. The biggest change: a reader can now get from nothing installed to a migration applied and rolled back without leaving the page.

I wrote it for a Go developer who has never used `migrate` before.

- **Before:** [before-GETTING_STARTED.md](before-GETTING_STARTED.md)
- **After:** [after-GETTING_STARTED.md](after-GETTING_STARTED.md)

<!-- demo:compare -->

## Change notes

| Problem in the original | Fix in the rewrite | Why |
| --- | --- | --- |
| No way to install the CLI | Step 1 gives the three most common installs, links the full list, and shows how to check it worked | A reader can't run the first command without it |
| Assumes the reader already understands up and down migrations | A short "What a migration is" section | Newcomers get the idea in two bullets instead of leaving to look it up |
| Commands use placeholders like `YOUR_DATABASE_URL` | A throwaway Postgres in Docker and one saved `DATABASE_URL` used in every command | Copy, paste and succeed beats translating placeholders |
| "You should fill them" with no sample SQL | Sample up and down files for a `users` table | Shows what a matched pair looks like |
| Flags `-ext`, `-dir` and `-seq` never explained | A short flag table | Readers know what they typed and can change it |
| No sign that anything worked | `version` prints `1`, plus a command to see the table | Every step ends with a check |
| "Just add the code to your app" with no code | A complete Go example that treats `ErrNoChange` as success | The most common next question, answered on the page |
| Up, down, up testing advice buried in a paragraph | Its own step, with the commands | Advice written as a step gets done |
| Team warnings (conflicts, idempotency, transactions, locking) mixed into the first steps | Grouped in "Before you work with a team" after the walkthrough | Keeps the first run short; warnings sit where they matter |
| Dirty-database recovery is one paragraph with a `VERSION` placeholder | Numbered recovery steps with a real example, and a note that `force` runs no SQL | The reader is stressed at this point and needs steps, not prose |
| Flag order differs between commands | Same order in every command | Fewer things for a reader to notice and doubt |
| Typos and filler ("it's real state", "erred", "Just to give you an idea", trailing colon in a heading) | Fixed, plain verbs throughout | Small errors cost trust in a getting-started page |
| Testing tools listed as bare URLs | Named links in Next steps, with what each is for | Readers can decide whether to click |

## Choices I made

- **PostgreSQL in Docker.** It matches the project's own Postgres tutorial, and Docker means nothing is left behind on the reader's machine. SQLite would need no server, but the default `go install` line only builds Postgres support.
- **Kept the original's advice.** Every warning in the original is still in the rewrite. I moved them, rewrote them as short bullets, and gave each one a reason.

## Credits

The original page is part of [golang-migrate/migrate](https://github.com/golang-migrate/migrate): Copyright (c) 2016 Matthias Kadenbach (original work) and Copyright (c) 2018 Dale Hui (modified work), used under the MIT License. The full license is in [LICENSE-golang-migrate.txt](LICENSE-golang-migrate.txt).
