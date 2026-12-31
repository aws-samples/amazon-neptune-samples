# Knowledge Graph Chatbot Full Stack Application Example

> [!WARNING]
> ## Archived: not maintained and not deployable as written
>
> This sample was archived on Dec 31 2026. It moved from `gremlin/chatbot-full-stack-application` to `archived/chatbot-full-stack-application`. The code is provided **as-is**, may contain outdated or vulnerable dependencies, and is **not** recommended for new deployments. No further updates, dependency patches, or support will be provided.
>
> **Do not use the "Deploying the Application" links below.** The CloudFormation templates and the container image they reference still exist, but the stack cannot create its chatbot (see the first reason below).

## Why this sample was archived

- **Amazon Lex V1 has ended.** The stack builds the bot with the Lex V1 model-building API (`lex:PutBot`, `lex:PutIntent` and related calls in `cfn-templates/lexbot-deploy.yaml`, through the `amazon_lex_bot_deploy` library). AWS ended support for Lex V1 on Sep 15 2025, and the V1 console and resources are no longer accessible. The bot cannot be created.
- **The web front end does not install or build.** `Chatbot.js` uses `AmplifyChatbot`, which Amplify UI removed. `index.js` and `Chatbot.js` use `import Amplify from "aws-amplify"` (the v5 default export, where v6 has only the named export), and `deployment/deploy.py` writes the v5 `aws_bots` configuration. `index.js` calls `ReactDOM.render`, which React 19 removed. `package.json` already declares `aws-amplify` 6, React 19 and `@material-ui/core` 4, whose peer dependency is React 17 or older, and `Layout.js` imports `clsx` without declaring it. Dependabot raised the versions while the source stayed on the old APIs.
- **The blog scraper finds no posts.** The packaged scraper (`code/lambda/blog-chatbot-blog-parser.zip`, built in 2022) selects posts with `h2[class="blog-post-title"] a[href]`. On Dec 31 2026 the AWS Database blog category page used `class="lb-bold blog-post-title"`, so the exact-match selector found no posts, and post links were relative paths (`/blogs/database/...`). The selectors for author, title, date, tags and body still matched on a current post. The stack would load an empty graph.
- **The Lambda functions run an unpatched runtime.** All five functions and all six Lambda layer resources in the templates use `python3.8`. Lambda deprecated that runtime on Oct 14 2024. Creating functions with it is blocked from Jul 29 2027 and updating them from Aug 31 2027, so the stack still deploys today but gets no security patches.
- **The container image is stale.** The `Dockerfile` builds on Ubuntu 20.04 and runs the development server (`yarn start`).

## What it would take to make this work

This is feasible, but it amounts to a rewrite, not a patch. Nothing below has been tried. My rough estimate is a few days of work.

1. **Replace the Lex V1 bot with a Lex V2 bot.** Remove the V1 custom resource (`lexbot-deploy.yaml` and its Lambda and layer) and define the bot with `AWS::Lex::Bot` or the Lex V2 API. Re-author the intents and slots from the V1 definition (`blog_chatbot_Export.json`, inside `blog-chatbot-lex-deploy.zip`). Do not plan on the console migration tool, since V1 resources are no longer accessible.
2. **Update the validation Lambda** (`blog_chatbot_author_validation`) to Lex V2's Lambda event and response format, which differs from V1.
3. **Rebuild the front end.** Replace `AmplifyChatbot` with your own chat component that calls Lex V2 through the AWS SDK for JavaScript v3 Lex Runtime V2 client, with credentials from the existing Cognito identity pool. Use the named `Amplify` import, `createRoot` from `react-dom/client`, a current Material UI (or plain CSS) in place of Material-UI 4, declare `clsx`, and regenerate the configuration `deploy.py` writes.
4. **Fix the scraper.** Select `h2.blog-post-title a[href]`, make relative links absolute with `https://aws.amazon.com`, and re-check the per-post selectors when you do it.
5. **Update the Lambda runtime.** Move the five functions to a supported Python runtime and rebuild the layers (gremlin-python, crhelper, Pillow, the blog parser dependencies and the Lex bot deploy library) for it. Use a `gremlinpython` release that matches the Neptune engine version.
6. **Replace the container.** Serve a static production build from Amazon S3 and CloudFront, or use a current Node base image. If you keep the container, publish it to your own Amazon ECR repository.
7. **Review the base stack.** The templates deploy Neptune through `v2/cloudformation-templates/neptune-base-stack.json`. Check its engine version and instance settings before reuse.


This folder provides a sample full stack application showing how to build a knowledge graph backed application with NLP and Natural Language search integration using Amazon Neptune, Amazon Comprehend, and Amazon Lex. This application has an accompanying blog post on the [AWS Databases blog](https://aws.amazon.com/blogs/database/category/database/amazon-neptune/). The functionality shown here is to highlight how an integration of these components can work together but is not meant to be an exhaustive example of best practices.

# Architectual Overview

The solution in this post demonstrates how to build a full-stack application to use NLP and natural language search techniques to power an intelligent data extraction and insight platform. We will show how to construct this type of application by leveraging an Ingest/Curate/Exploit development paradigm that we have found works well to develop knowledge graph backed applications. To ingest data into our we will be using Python and Beautiful Soup (https://www.crummy.com/software/BeautifulSoup/) to scrape the AWS Database Blog site to generate and store semi-structured data which will be stored in our knowledge graph which is powered by Amazon Neptune. After we ingest this data we will enhance and curate our semi-structured data by using Python to call Amazon Comprehend to extract named entities from the blog post text. We will then connect these extracted entities within our knowledge graph to provide more contextually relevant connections within our blog data. Finally, we will wrap up our architecture by creating a React-based smart application, powered by Amazon Lex and AWS Amplify, that provides a web-based chatbot interface which will exploit the connected nature of the data within our knowledge graph to provide contextually relevant answers to questions asked.

# Deploying the Application

Now that we know what we are going to build let’s take a look at how to deploy the sample solution. Before getting started we need a few things.

- A machine running Docker, either a laptop or a server
- An AWS account with the ability to create resources

With these prerequisites completed the next step is to run the CloudFormation deployment script which will:

- Deploy all the Lambda Functions
- Deploy the API Gateway required for our web application
- Deploy the Amazon Lex chatbot and configure the appropriate intents
- Create the Amazon Cognito Identity pool required for our chatbot to connect
- Run code that scrapes the blog posts, enhances the data, and loads it into our knowledge graph with data from the AWS Database blog
- Return the configuration values required for our web application to connect

To run the script click on the link below for the region you would like to create the resources in:

- [us-east-2](https://us-east-2.console.aws.amazon.com/cloudformation/home?region=us-east-2#/stacks/create/review?templateURL=https://aws-neptune-customer-samples.s3.amazonaws.com/chatbot-blog/cfn-templates/overall.yaml)

- [us-east-1](https://us-east-1.console.aws.amazon.com/cloudformation/home?region=us-east-1#/stacks/create/review?templateURL=https://aws-neptune-customer-samples.s3.amazonaws.com/chatbot-blog/cfn-templates/overall.yaml)

- [us-west-2](https://us-west-2.console.aws.amazon.com/cloudformation/home?region=us-west-2#/stacks/create/review?templateURL=https://aws-neptune-customer-samples.s3.amazonaws.com/chatbot-blog/cfn-templates/overall.yaml)

- [eu-west-2](https://eu-west-1.console.aws.amazon.com/cloudformation/home?region=eu-west-1#/stacks/create/review?templateURL=https://aws-neptune-customer-samples.s3.amazonaws.com/chatbot-blog/cfn-templates/overall.yaml)

Upon completion of the CloudFormation template the output tab will list the following values which you will need to run the web front end.

- ApiGatewayInvokeURL
- IdentityPoolId

With these values copied you can run the following command to create the web interface for this, pasting in the appropriate parameters:

`docker run -td -p 3000:3000 -e IDENTITY_POOL_ID=<IdentityPoolId Value> -e API_GATEWAY_INVOKE_URL=<ApiGatewayInvokeURL Value> -e REGION=<Selected Region> public.ecr.aws/a8u6m7l5/neptune-chatbot:latest`

Once this container has completed you can access the web application at http://localhost:3000/.

# Using the Application

Once you have sucessfully started the application you can try out the chatbot integration with some of the following phrases:

- Show me all posts by Ian Robinson
- What has Dave Bechberger written on Amazon Neptune?
- Have Ian Robinson and Kelvin Lawrence worked together
- Show me posts by Taylor Rigg
  (This should prompt for Taylor Riggan then answer "Yes")
- Show me all posts on Amazon Neptune

Refreshing the browser will clear the canvas and chatbox.

# Clean up

To clean up the resources being used you can delete the CloudFormation stack created.
