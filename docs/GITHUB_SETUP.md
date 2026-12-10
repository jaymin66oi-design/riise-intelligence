# Publishing on GitHub

## Repository creation

The connected GitHub connector can write to existing repositories, but it does **not** expose a create-repository operation. Create a new repository named `riise-intelligence` on github.com in your account, **without** adding a README/gitignore/license (they are in this project). Then upload these files or run:

```bash
git init
git add .
git commit -m "Initial Riise research prototype"
git branch -M main
git remote add origin https://github.com/jaymin66oi-design/riise-intelligence.git
git push -u origin main
```

Set your own Git identity with `git config user.name` and `git config user.email` before committing. Do not use someone else's email/name to fabricate authorship.

## Credits and the GitHub Contributors view

The README and CONTRIBUTORS file list **Vishruti-codes first**, **jaymin66oi-design second**, as requested. GitHub's native Contributors graph is based on real commit history; it cannot be forced to respect this ordering through metadata. For Vishruti-codes to appear in the graph, have them contribute an authentic commit through their account (e.g. reviewing/improving documentation or code). Invite as a collaborator through GitHub Settings → Collaborators if appropriate.

## Enable automatic scan

Use Actions → `Research scan (opt-in)` → Run workflow. Review `.github/workflows/daily.yml` before uncommenting schedule. This workflow stores a downloadable artifact, not a persistent dashboard database, and must not be mistaken for a 24/7 service.
