# Archived samples

The samples in this folder are archived. They are no longer maintained, they are provided as-is, and they are not recommended for new deployments. Neither one can be deployed as written today. Each README lists why, and what it would take to make the sample work again.

| Sample | Archived | Why | Original location |
| --- | --- | --- | --- |
| [Amazon Neptune with Amundsen](./amazon-neptune-and-aws-cdk-for-amundsen/README.md) | Dec 31 2026 | Amundsen was archived upstream on Sep 10 2026, and the stack pins 2021-era infrastructure and packages | `amazon-neptune-and-aws-cdk-for-amundsen` |
| [Knowledge Graph Chatbot Full Stack Application](./chatbot-full-stack-application/README.md) | Dec 31 2026 | Amazon Lex V1 ended on Sep 15 2025, the web front end uses removed Amplify and React APIs, and the blog scraper no longer matches the AWS blog markup | `gremlin/chatbot-full-stack-application` |

Each original location now holds a short README that points here, so links from blog posts and bookmarks still lead somewhere useful.

## What archived means in this repository

- Dependabot version updates are not configured for anything in this folder, so it gets no update pull requests.
- CodeQL skips this folder.
- Dependabot security alerts can still appear for lockfiles here, because GitHub raises alerts for every manifest in the repository and offers no way to exclude a path. Those alerts are dismissed as not used instead of being fixed.
- The code may contain outdated or vulnerable dependencies. Do not run it in an account that holds production workloads.
- A sample can be removed from this folder in the future. Git history keeps the full content.

## Reviving a sample

Both samples would need real work, closer to a rewrite than a patch. The "What it would take" section in each README is a starting point written on Dec 31 2026. It lists what was verified on that date and what was not.
