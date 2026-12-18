> **After:** my rewrite of golang-migrate's getting-started page, written as a portfolio sample. It isn't part of the official project docs. See [README.md](README.md) for what changed and why, and [before-GETTING_STARTED.md](before-GETTING_STARTED.md) for the original.
>
> Based on the original page: Copyright (c) 2016 Matthias Kadenbach (original work) and Copyright (c) 2018 Dale Hui (modified work), used under the MIT License. The full license is in [LICENSE-golang-migrate.txt](LICENSE-golang-migrate.txt).

---

# Getting started

This guide takes you from nothing installed to a working migration you can apply and roll back. It takes about 10 minutes.

You'll use the `migrate` command-line tool (CLI) with a throwaway PostgreSQL database in Docker. The same steps work with any [supported database](https://github.com/golang-migrate/migrate/blob/master/README.md#databases); only the database URL changes.

## What a migration is

A migration is a pair of SQL files that change your database schema in small, numbered steps:

- The **up** file makes a change, such as creating a table.
- The **down** file undoes it, such as dropping that table.

`migrate` records which version your database is at, so it knows which files to run next.

## Before you begin

You need:

- A terminal on macOS, Linux, or Windows.
- [Docker](https://docs.docker.com/get-docker/), to run the sample database. If you already have PostgreSQL running, you can use it instead.

## Step 1: Install the CLI

Pick the line for your system:

```bash
# macOS (Homebrew)
brew install golang-migrate

# Windows (Scoop)
scoop install migrate

# Any system with Go 1.16 or later (PostgreSQL support only)
go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest
```

For prebuilt binaries, Linux packages, and builds for other databases, see the [CLI installation guide](https://github.com/golang-migrate/migrate/blob/master/cmd/migrate/README.md#installation).

Check that it worked:

```bash
migrate -version
```

You should see a version number, such as `v4.x.x`.

## Step 2: Start a database

Start PostgreSQL in Docker:

```bash
docker run --name migrate-demo -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres:16
```

Save the database URL in a variable, so you don't have to retype it:

```bash
export DATABASE_URL='postgres://postgres:password@localhost:5432/postgres?sslmode=disable'
```

`sslmode=disable` turns off encryption, which is fine for a local test database. Don't use it in production. For other URL formats, see [Database URLs](https://github.com/golang-migrate/migrate/blob/master/README.md#database-urls).

## Step 3: Create a migration

```bash
migrate create -ext sql -dir db/migrations -seq create_users_table
```

| Flag | What it does |
|---|---|
| `-ext sql` | Gives the files a `.sql` extension. |
| `-dir db/migrations` | Puts them in `db/migrations`, creating the folder if needed. |
| `-seq` | Numbers them 000001, 000002, and so on. Without it, files are named with a timestamp. |

You now have two empty files:

```
db/migrations/000001_create_users_table.up.sql
db/migrations/000001_create_users_table.down.sql
```

## Step 4: Write the up and down SQL

In `000001_create_users_table.up.sql`, create the table:

```sql
CREATE TABLE users (
    id    serial PRIMARY KEY,
    email varchar(300) UNIQUE NOT NULL
);
```

In `000001_create_users_table.down.sql`, undo exactly that change:

```sql
DROP TABLE users;
```

## Step 5: Apply the migration

```bash
migrate -path db/migrations -database "$DATABASE_URL" up
```

Check the version `migrate` recorded:

```bash
migrate -path db/migrations -database "$DATABASE_URL" version
```

It prints `1`. To see the new table, run:

```bash
docker exec migrate-demo psql -U postgres -c '\d users'
```

## Step 6: Roll back and reapply

Before you commit a migration, check that it works in both directions:

```bash
migrate -path db/migrations -database "$DATABASE_URL" down 1
migrate -path db/migrations -database "$DATABASE_URL" up
```

If the down file left something behind, the second `up` fails. Fix the down file and try again.

You're done. When you're finished, remove the test database with `docker rm -f migrate-demo`.

## Run migrations from your Go app

You can also run migrations when your app starts. Import the library with the drivers you need:

```go
package main

import (
    "errors"
    "log"

    "github.com/golang-migrate/migrate/v4"
    _ "github.com/golang-migrate/migrate/v4/database/postgres"
    _ "github.com/golang-migrate/migrate/v4/source/file"
)

func main() {
    m, err := migrate.New(
        "file://db/migrations",
        "postgres://postgres:password@localhost:5432/postgres?sslmode=disable",
    )
    if err != nil {
        log.Fatal(err)
    }
    if err := m.Up(); err != nil && !errors.Is(err, migrate.ErrNoChange) {
        log.Fatal(err)
    }
}
```

`ErrNoChange` means the database is already up to date, so it isn't treated as a failure.

## Before you work with a team

- **Watch for conflicting migrations.** Two people can each create migration 000005 on separate branches. Check for this in code review. [Issue #179](https://github.com/golang-migrate/migrate/issues/179#issuecomment-475821264) has more background.
- **Decide whether to use `IF EXISTS` and `IF NOT EXISTS`.** These make a migration safe to run twice, but they can hide mistakes. For example, if a down file forgets to drop a table, a plain `CREATE TABLE` in the next up fails and shows you the problem; `CREATE TABLE IF NOT EXISTS` doesn't.
- **Wrap multi-statement migrations in a transaction**, if your database supports it. If one statement fails, none of them are applied.
- **Use a database that supports locking if more than one copy of your app runs migrations.** Otherwise two copies can run the same migration at once.

## If a migration fails

If a migration fails partway, `migrate` marks the database **dirty** and won't run anything else. You'll see:

```
Dirty database version 1. Fix and force version
```

To recover:

1. Check the database to see whether the failed migration was applied fully, partly, or not at all.
2. Undo any partial change by hand, and fix the migration file.
3. Tell `migrate` which version the database is really at. If migration 1 never applied, or you undid it, that's version 0:

    ```bash
    migrate -path db/migrations -database "$DATABASE_URL" force 0
    ```

4. Run `up` again.

`force` only changes the recorded version. It doesn't run any SQL. For a worked example, see [this comment on issue #282](https://github.com/golang-migrate/migrate/issues/282#issuecomment-530743258).

## Next steps

- [PostgreSQL tutorial](https://github.com/golang-migrate/migrate/blob/master/database/postgres/TUTORIAL.md): adds a second migration that uses a transaction.
- [Migration best practices](https://github.com/golang-migrate/migrate/blob/master/MIGRATIONS.md)
- [FAQ](https://github.com/golang-migrate/migrate/blob/master/FAQ.md)
- [CLI reference](https://github.com/golang-migrate/migrate/blob/master/cmd/migrate/README.md#usage): every command and flag.
- To test migrations in a disposable container, try [dktest](https://github.com/dhui/dktest) or [dockertest](https://github.com/ory/dockertest).
