# Moved: Knowledge Graph Chatbot Full Stack Application Example

> [!WARNING]
> **This sample was archived on Dec 31 2026.** It is not maintained and cannot be deployed as written. It now lives in [`archived/chatbot-full-stack-application`](../../archived/chatbot-full-stack-application/README.md). This page remains so that links from blog posts and bookmarks still lead somewhere. The CloudFormation quick-launch links and container image from the old README still exist, but the stack they create cannot build its chatbot, so do not use them.

## Why it was archived

- Amazon Lex V1 ended on Sep 15 2025, and the stack creates its bot with the Lex V1 API.
- The web front end uses APIs that Amplify UI and React 19 removed (`AmplifyChatbot`, the `aws-amplify` default import, `ReactDOM.render`), so it does not install or build.
- The blog scraper's post selector no longer matches the AWS Database blog markup, so the stack would load an empty graph.
- The Lambda functions run `python3.8`, which Lambda deprecated on Oct 14 2024.

## What it would take to make it work

This is feasible but amounts to a rewrite: a Lex V2 bot and an updated validation Lambda, a rebuilt front end that calls Lex V2 directly, a fixed scraper, a supported Lambda runtime with rebuilt layers, and a new way to host the web app.

The full list is in the [archived README](../../archived/chatbot-full-stack-application/README.md).
