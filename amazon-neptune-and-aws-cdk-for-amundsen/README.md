# Moved: Amazon Neptune and AWS CDK for Amundsen

> [!WARNING]
> **This sample was archived on Dec 31 2026.** It is not maintained and cannot be deployed as written. It now lives in [`archived/amazon-neptune-and-aws-cdk-for-amundsen`](../archived/amazon-neptune-and-aws-cdk-for-amundsen/README.md). This page remains so that links from blog posts and bookmarks still lead somewhere.

## Why it was archived

- Amundsen was archived upstream on Sep 10 2026, so its frontend, metadata and search images no longer receive fixes.
- The stack pins old infrastructure: Elasticsearch 6.7 through a deprecated CDK construct, Neptune engine 1.0.4.2, RDS PostgreSQL 12.10 and an Amazon Linux 2 databuilder image with 2021-era Python packages.
- The sample data bucket named in `cdk.json` returned 403 to anonymous requests on Dec 31 2026.

## What it would take to make it work

- Decide whether to build on a project that is archived upstream. Maintained alternatives include OpenMetadata, DataHub, and OpenLineage with Marquez.
- If you still want Amundsen: build and host the service images yourself, replace Elasticsearch with Amazon OpenSearch Service, update the Neptune and RDS engine versions, rebuild the databuilder on a supported Python, align the CDK tooling versions, and load the sample data from the repository copy.

The full list, with the specifics behind each point, is in the [archived README](../archived/amazon-neptune-and-aws-cdk-for-amundsen/README.md).
