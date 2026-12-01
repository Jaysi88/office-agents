# Launch checklist

Goal: give a stranger a reason to star [Jaysi88/office-agents](https://github.com/Jaysi88/office-agents). This is a list of work. It is not a forecast, and it does not claim a star count.

## Before any post

- [ ] Review and merge the release pull request
- [ ] Run `python3 scripts/run_tests.py` and `node scripts/validate-skills.mjs` on the merged tree
- [ ] Click the quickstart clone on a clean machine and confirm the sample report prints
- [ ] Read `README.md` and `README.my.md` on a phone-width window
- [ ] Read the payment table in `PRICING.md` and confirm it is the address you still want public. Do not add a second, different address in a post
- [ ] Record a real GIF only if you are ready to show it. See [media/README.md](media/README.md)
- [ ] Pin the repository on the GitHub profile when you want it seen
- [ ] Suggested GitHub About text, if you want to replace the current description. This file does not change the setting:

```text
Free, open-source AI agents for small offices: CV screening, crew certificate tracking, inquiry FAQ bot, and quote/invoice drafting. For recruitment, crew/manning, and shipping offices worldwide.
```

Suggested topics: `ai-agents`, `agent-skills`, `recruitment`, `shipping`, `open-source`

## README

- [ ] The first screen says who it is for and shows a command that runs
- [ ] The four agents are one click away
- [ ] Free and paid are both visible, and paid is optional
- [ ] No testimonial, download count, or star count was added
- [ ] The language table matches the files that exist

## Demo GIF

Skip the GIF rather than posting a fake one. If you record:

- [ ] Fictional samples only
- [ ] One command, one shortlist, one escalated reply, one draft with the missing list
- [ ] End on the repository URL
- [ ] File path `docs/media/demo.gif`, linked from both READMEs

## X

Post from the maintainer account. One post is enough. Do not buy reach.

```text
Small offices still screen CVs and chase certificate dates in spreadsheets.

Office Agents is free and MIT-licensed:

- CV shortlist with reasons
- crew certificate expiry list (offline, in the office timezone)
- FAQ replies that escalate when the file is silent
- quote and invoice drafts

https://github.com/Jaysi88/office-agents
```

A second post can be the Burmese README link, written by someone who speaks Burmese, not a machine paste you have not read.

## Reddit

Read each community's rules before posting. Lead with the free tool. The paid setup is a line at the end, not the headline.

Candidates to check, not a promise they allow promotion: r/SideProject, r/selfhosted, and a recruiting or maritime community you already participate in.

```text
I open-sourced four small-office agents (MIT): CV screening with quoted reasons, an offline crew-certificate expiry check, FAQ replies that escalate instead of guessing, and quote/invoice drafts that leave tax blank when you did not set it.

https://github.com/Jaysi88/office-agents

Python standard library only for the checkers. Feedback on the skills welcome.
```

## Hacker News

Use Show HN. Say you maintain it. Do not open with a price.

```text
Show HN: Office Agents – free skills for CV screening, crew certificates, FAQ replies, and quote drafts

Four Agent Skills folders for small offices. They run on files you already have. The certificate checker and the invoice math are offline Python. Samples are fictional.

https://github.com/Jaysi88/office-agents
```

## Product Hunt

Wait until the README quickstart has been run by someone other than the author, and until a real GIF exists if the form asks for one. Do not launch with a mock screenshot.

- [ ] Name, one-sentence description, and the repository URL
- [ ] Maker is the maintainer
- [ ] First comment states what is free and what is paid setup
- [ ] No invented user counts

## Lists and indexes

- [ ] Search GitHub for awesome-lists that already catalog Agent Skills. Read their contributing rules. Open a pull request only if the list wants entries like this
- [ ] After real installs, `npx skills add Jaysi88/office-agents` can cause the pack to show on [skills.sh](https://skills.sh). A listing is not guaranteed. Do not ask people to install it only to inflate a counter

## Translations and local communities

English is the source. Post a translation only where the file exists and a person has read it.

- [ ] Burmese post, if you want one, links [README.my.md](../README.my.md) and uses communities whose rules allow it. [CodeHub](https://codehub.nextwavefusion.com/) is one place the project already lives
- [ ] Do not translate the samples in the repository just for a launch post

## After the posts

- [ ] Answer issues with the skill name and whether a sample command reproduces the report
- [ ] Put user-visible changes in `CHANGELOG.md`
- [ ] Do not add a testimonial you do not have

## Do not

- Buy stars, followers, or installs
- Invent usage numbers, quotes, or customer names
- Post into unrelated communities
- Post a payment address that is not the one in the latest `PRICING.md`
