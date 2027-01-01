# Hassbot AIQ: how the chat on hassgroup.com works and how to switch it on

Hassbot is the chat on hassgroup.com. The website never holds the Claude API key. The site sends each chat to a small
server (a Cloudflare Worker), the server adds Hassbot's rules and knowledge and passes it to Claude, and the answer comes back.

## Files here
- `rules.txt`: how Hassbot behaves (fair housing, no advice, no promises, hand off to Andy). Edit this to change its behavior.
- `local-notes.txt`: Andy's own local knowledge. Add facts here, one per line. This is where Hassbot's "deep knowledge" grows.
- `worker.template.js`: the server code.
- `worker.js`: BUILT by `build.py`. The server code with the rules, the notes and the text of the site's pages baked in.
  This is the one file that goes into Cloudflare.

Hassbot also reads the words on the site's own pages (Sell, Buy, Areas, Listings, Search, About, International, AI, Contact
and the Garden Residence page), so a price or a market figure changed on the site changes in Hassbot at the next build.

## Switching it on (one time)
1. Cloudflare account (free plan is enough) > Workers & Pages > Create > Worker. Name it `hassgroup-hassbot`.
2. Edit code: replace everything with the contents of `worker.js`. Deploy.
3. Worker > Settings > Variables and Secrets: add a **Secret** named `ANTHROPIC_API_KEY` holding a Claude API key
   made for this (name the key `hassgroup-hassbot` in the Claude Console). Andy or Jarvis pastes the key. It goes nowhere else.
4. In the Claude Console, open Spend limits and set the Monthly spend limit for that key's workspace to the budget
   (Andy: $100 a month). Claude stops answering for the month when the limit is reached; the site then shows the phone number.
5. Copy the Worker's address (it looks like `https://hassgroup-hassbot.<account>.workers.dev/`).
6. In `build.py` set `HASSBOT_ENDPOINT = "<that address>"`, rebuild, publish. The Ask Hassbot button and the home page
   section appear on the live site only when this is set.

## After any change to rules, notes or site pages
Run `python3 build.py <output folder>`, paste the new `worker.js` into the Worker, deploy, and publish the site.

## Settings on the Worker
- `ANTHROPIC_API_KEY` (Secret, required).
- `MODEL` (optional). Default `claude-sonnet-5-6`. `claude-haiku-5-5` costs far less per question.
- `ALLOWED_ORIGINS` (optional). Default `https://hassgroup.com,https://www.hassgroup.com`. Other sites are refused.

## Limits built in
- Only hassgroup.com can call it. A question is capped at 1,000 characters (500 in the chat box), a chat at the last 12 turns.
- Hassbot cannot see live MLS listings. The CRMLS search on the Search page is a sealed window. Letting Hassbot search listings
  needs an MLS data feed (IDX/RESO API), which is a separate project.
- The chat is not saved anywhere. It lives in the visitor's browser tab.

## What was tested (12/31/2026)
- The server file, with a stand-in for Claude: allowed and refused sites, bad input, long chats, busy and error replies.
- The chat box in a browser against the server file: open, ask, follow-up, carry to the next page, phone sizes, failures.
- NOT tested: a real Claude API call from Cloudflare, and Hassbot's real answers. Test both before telling the public.

## The private Claude preview
`python3 build.py <folder> --preview` builds a copy where Hassbot answers through the viewer's own Claude account
(no server, no key). That copy is for Andy's preview only and is never published to hassgroup.com.
