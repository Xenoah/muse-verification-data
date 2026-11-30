# Paper 032 evidence notes — Claude Duet claim audit (checked 2026-11-27 JST)

## Primary sources fetched directly (browser.open, crawl stamp 2026-11-26 20:48 UTC = 2026-11-27 05:48 JST)
1. Product page https://claude.com/product/claude-duet
   - "Powered by Opus 5.5. Available in Pro, Max, and Ultra plans in the US, India, Indonesia, Brazil & Japan."
   - "Claude Duet is a research preview on a waitlist for Claude Pro, Max, and Ultra subscribers in the US, India, Indonesia, Brazil & Japan. Team and Enterprise plans are not included yet."
   - Approval: "asks you before sensitive operations like sending messages or paying"; morning brief; works on own cloud computer; background checks count toward plan usage limits; may misread a thread / miscalibrate urgency.
   - NO total connector count displayed on this page (extracted full text, 96 lines).
2. Help center https://support.claude.com/en/articles/17631495-get-started-with-claude-duet (page metadata: Updated 2026-11-26T19:10:50Z)
   - Asks before: sends a message, makes a payment, signs a document, deletes anything.
   - Pricing: included with Pro, Max, and Ultra at no extra cost during preview. Usage: plan limits incl. 5-hour session + weekly, same rate as chat; background work (morning brief, check-ins) counts. Limit resets expire December 15, 2026.
   - If user can't approve right away, Duet finishes the rest of the task and brings the approval back later. Numbers/summaries cite which email/file/spreadsheet they came from. Prompt-injection warning. Password typed into separate form on device, sent straight to browser.
   - Purchases: asks before each purchase; one-time card per purchase; Link and Shop Pay only in Duet for now.
   - Mistakes: misreading a thread, misjudging what's urgent.
   - NOTE: the bullet lists under "Who can get access" and "Limitations" did not render in text extraction — those details were NOT read directly; do not state them as directly verified.
3. Marketplace top https://claude.com/marketplace (same crawl stamp)
   - Sections: add connectors/plugins, buy agents/products, scale with service partners. NO total count displayed in extracted text.

## Announcement (2026-10-21) — not fetched directly (no verbatim URL obtained); content cross-checked via multiple independent secondary reports that quote it consistently
- Research preview opened 2026-10-21; US Pro/Max waitlist; Team/Enterprise excluded at launch; Opus 5.5 (released 2026-09-22); cloud VM + own browser; morning brief; checks connected apps every few hours; approval before send/pay/sign/delete; "more than 6,000 connectors and plugins in the Claude Marketplace" (Anthropic's own aggregation, quoted by Inc, FoneArena, Business Today, 36kr, etc.).

## India expansion (2026-11-25) — secondary reports of Anthropic's India blog post (PTI-based, multiple outlets consistent)
- The Hindu BusinessLine / Inc42 / Telegraph India / News18 / Rediff (PTI, Nov 25): India — Pro/Max/Ultra waitlist, Team PUBLIC beta, Enterprise PRIVATE beta; 35 languages; standalone iOS/Android + claude.ai.
- Gadgets360 (Nov 26): product page updated Wednesday to add FOUR countries: India, Indonesia, Brazil, Japan (plus US = 5).
- DISCREPANCY: product page (fetched Nov 27) says Team/Enterprise "not included yet" globally, while India reports say Team public beta / Enterprise private beta in India. Unresolved within Anthropic's own public materials as of 2026-11-27.

## "6,000+" count check — third-party full-directory counts (each dated, all Nov 2026)
- useflori: 1,062 connectors on claude.com marketplace, 2026-11-03.
- DirJournal: 1,071 connectors, 16 categories, 2026-11-05 (369 on 2026-06-19; ~50 at start of 2026).
- Callstand: 1,096 connectors (964 web + 132 desktop), 2026-11-09; plugins listed separately 529.
- squad.so: 1,126 connectors + 531 plugins, 2026-11-14.
- vickylalwani: directory 1,138 connectors, 2026-11-18.
- jeffkliu (read 2026-11-06): Marketplace 529 plugins; connectors directory 1,090; official Claude Code marketplace 317 plugins; community marketplace 2,283 plugins.
- Derived: mid-Nov official-directory connectors+plugins = 1,126+531 = 1,657 = 27.6% of 6,000. Adding community marketplace 2,283 → 3,940, still below 6,000.
- One secondary blog (shm.studio) claims 6,368 "MCP integrations" from community GitHub data (Oct 2026) — different definition (all MCP integrations, not Marketplace listings); unverified here, recorded as a definitional lead only.
- Conclusion: as of Nov 2026 the 6,000+ figure cannot be reproduced by counting public listings; Anthropic does not publish its counting definition on the current product/help/marketplace pages (no total shown on the latter two fetched pages).

## Prior work (先行研究)
- claude-code-lab.com (Japanese, checked 2026-10-24 snapshot): already collated announcement/product/help into a 3-tier table (auto / approval / prohibited even with approval: securities trading, inter-account fund transfers) and reproduced a morning brief with Claude Code across 3 models. => This paper's uniqueness is narrowed to: (1) the 2026-11-27 re-audit showing claim drift in ~5 weeks (1→5 countries, Pro/Max→+Ultra, Team/Enterprise contradiction), (2) the decomposition attempt of the 6,000+ figure against dated directory counts.
- Multiple English explainers (maccus.fr, systemdesignsimple, CoAI) summarised official pages at Oct/Nov snapshots; none tracked the Nov 25-26 expansion against the product page.

## Not verified / limits
- Product itself not used: user's Claude sign-in not established; no waitlist registration performed (user action required per dossier).
- Announcement page not fetched directly; India blog post not fetched directly (PTI-based reports used).
- Help-center bullet lists for access requirements and limitations did not render in extraction.
