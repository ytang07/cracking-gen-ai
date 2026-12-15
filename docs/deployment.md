# Deploy the blog on Cloudflare

The Astro static website reads the same Markdown posts and metadata as the GitHub collection.

## Before deploying

Install Node.js 24+ and run these commands from the repository root:

```sh
npm ci
python3 scripts/catalog.py build --check
npm run test:site
npm run build
npm run test:build
```

The build writes the website to `site/dist/`. Use `npm run dev` for a local preview. Commit and push the source files and `package-lock.json` to the connected GitHub repository. Keep the build output and `node_modules` out of Git.

## Cloudflare Pages

In the connected Pages project's build settings, use:

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Framework preset | Astro, or None with the explicit settings below |
| Root directory | Leave blank (repository root) |
| Build command | `npm run build` |
| Build output directory | `site/dist` |
| Environment variable | `NODE_VERSION=24` |

Keep the root directory at the repository root: the site needs access to `posts/` and `graph/` alongside `site/`.

Push to `main` to trigger a deployment. If the project already attempted a build before the website existed, save these settings and retry the deployment after pushing. Check the resulting `*.pages.dev` URL, a post page, a topic page, and the post's “Read first” / “Continue with” links.

For a custom domain, use the project's Custom domains screen. Once the production address is known, add `SITE_URL=https://your-domain.example` to the build environment and redeploy. This sets canonical URLs, RSS links, and the sitemap to the permanent address. Without it, the build uses `CF_PAGES_URL` when Cloudflare provides that variable.

## Cloudflare Workers with static assets

If the dashboard has a Deploy command field rather than a Build output directory field, you connected a Workers project. The same static site works there, using `site/wrangler.jsonc`:

| Setting | Value |
| --- | --- |
| Root directory | Repository root |
| Build command | `npm run build` |
| Deploy command | `npx wrangler deploy --config site/wrangler.jsonc` |
| Production branch | `main` |
| Build environment | `NODE_VERSION=24`, `SITE_URL=https://your-production-address` |

Set the `name` in `site/wrangler.jsonc` to match your Workers project if you chose a different name. Wrangler serves the static assets from `site/dist`, with the directory resolved relative to the config. You do not need server code. For Workers, set `SITE_URL` before building; otherwise canonical URLs can point to localhost. You can use the assigned `workers.dev` address first, then switch to your custom domain and redeploy.

## Images and new posts

Put images under `posts/<post-id>/assets/` and refer to them from the article:

```markdown
![Diagram of the feedback loop](assets/feedback-loop.webp)
```

The website builds an asset URL under `/post-assets/<post-id>/`; GitHub continues to display the original relative image. Prefer optimized WebP, AVIF, PNG, or JPEG. For Cloudflare Pages, each deployed file must be at most 25 MiB; larger media can live in object storage such as R2.

To publish, edit or add posts, run `python3 scripts/catalog.py build`, and push the changed source files and generated graph/navigation. Cloudflare rebuilds the website from the same content. See [the contribution guide](../CONTRIBUTING.md) for the full content checks.
