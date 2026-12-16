---
name: human-language
description: Make a work email or chat message read as typed by a busy person, not generated. It uses habits drawn at random, sentences borrowed from real sent mail (a private bank the person can build from their own Outlook or Teams messages), a check against the wording of the notes, and a cold read by a fresh subagent that scores how likely a person typed it. Use when drafting an email, Teams or Slack message someone will send under their own name, for "make it sound human", "does this sound like AI", "make it sound like me", "write it the way our COO would", or when another skill hands a draft here. Not for reports, board papers, slides or docs, which stay plain and even. Writing only. It never sends anything.
---

# Human language

Correct, even and complete prose is itself the tell. Blind reviewers (GPT and Opus, one email per
call) pick model drafts out by their polish and tidy order, and call real emails human for their
slips, uneven weight and odd asides. The rules below come from 80 emails typed by two executives,
and from 25 rounds of blind tests. In the latest round (2026-10-02, 10 cases, the
20 drafts that ran the GPT cold read) this version scored 88.6 for human likelihood on short emails
and 82.6 on long, against 90.5 and 87.0 for the real emails, with overall quality 7.76 of 10
against the real emails' 8.10. Those numbers used a GPT model for the section 5 cold read; the
subagent cold read below is untested.

The aim is correct and warm. Spoken grammar is fine (a fragment, "and" or "so" to start a
sentence, a comma where a writer would use a full stop); a typo or a wrong word never is.

Emails and chat messages only. Skip it for reports, board papers, slides and docs, and skip all of
it when the person says "plain". A calling skill keeps its own rules for the reader; where its
greeting or sign-off rules disagree with sections 2 and 4, these win.

## 1. Every draft

Fix all of these before showing it:
- no em dashes or en dashes used as dashes
- no "not X, but Y", "it's not just X, it's Y", "rather than"-contrasts that only add weight
- no groups of three used for rhythm, no matching sentence shapes in a row, no run of "Label:
  clause" bullets
- no closing line that repeats the point, no "let me know if you have any questions"
- no bold labels or headings in a chat message, no emoji, no exclamation marks
- no filler or openers: just wanted to, just checking in, quick one, happy to, hope this helps, I
  hope this finds you well, reach out, circle back, great question, absolutely, so you're aware,
  as an interim step, once everything is back up and steady, X is keen on Y but this is a poor
  start, following up on, passing on, in an awkward position
- none of: leverage, ensure, seamless, robust, streamline, crucial, key (as an adjective), delve,
  navigate, landscape, journey, exciting, unlock, empower, holistic, synergy, deep dive
- no stacked hedges ("might potentially"), one hedge at most, where it is true
- no unquantified inflation ("much shorter", "significantly", "in days") unless the number is there
- the subject line matches the body: never "no decision needed" over a question
- every sentence adds a fact the reader did not have
- read it as the sender typing on their phone. If they would not type it, cut it.

## 2. Sound like a person typed it

- Uneven paragraphs. Most are one or two sentences, and one can run to three or four where the
  thought does. A run of same-length paragraphs reads as generated.
- Contractions in a quick note. In anything longer, the full form most of the time ("we have",
  "it is"), with a contraction now and then: in 10 real emails by those executives, long ones used one
  contraction per 100 words and short ones two.
- Leave out what the reader already knows: their own role, who is copied, what the subject line
  says.
- Say the thing the way it is said out loud, not the polished version: "it's down for customers in
  WA", not "customers in Western Australia are experiencing degraded service". If a phrase sounds
  like a summary of the situation, say the situation, in the fewest everyday words.
- No map of the email. Never announce what it covers ("Following up on the two things we talked
  about:") or open a paragraph with a topic label ("On the limits,"). Start with the first thing.
- Thanks and pushback are two sentences. Never "Thanks for X, but Y" or "That helps, but": the
  pivot is the staged contrast reviewers flag.
- No ask the facts do not have. When nothing is asked of the reader, the email ends on the last
  fact. Never add a request line to give it an ending.
- Looping someone in: name them with the point ("@<name> FYI, can you check the March ones?").
  Never narrate the forward ("Passing on the CEO's note below"); the quoted thread shows it.
- When you have the link, paste it. Not "it's on the Confluence page".
- Write from the facts, never from the wording of the notes, which is flatter than speech and
  carries straight into the draft as a summary. Over about 80 words, first write each fact as three
  to five keywords and draft from the keywords only. Then run `python3 overlap.py <draft> <notes>`
  (next to this file): it lists every run of three or more words the draft shares with the notes.
  Reword each one the way you would say it across a desk, unless it is a name, a product, a number
  or a term the people doing the work use ("hotfix", not "a small fix released on its own").
- Not one fact per sentence. Join two facts that belong together with "and" or a comma, and let one
  sentence run long. Tell it in the order it happened or the order you found it, not sorted into
  problem, evidence, ask.
- Make each point once. A problem stated before the ask is not stated again after it.
- Over about 120 words, write it as a report, not a chat. It is fine, and more like the real emails,
  to say what was done without saying who ("the keys have been revoked", "a rate limit has been
  added"), and to run two or three actions into one long sentence with commas and a final "and".
  After the greeting, a report starts with the event itself ("This morning support noticed..."),
  never with a line about the email.
- Over about 120 words, give the points uneven weight. One or two get a full sentence with the
  reason or what you make of it; the rest go in passing, two to a sentence or half a clause each.
  Leave one thing the reader already knows unexplained (the doc they sent, the number from the
  call). Repeat the key noun rather than finding a synonym, and end on a short offer or the next
  step, never a summary.
- Cut a "so ..." or "which means ..." clause that explains what the reader can already see: "so
  we're both working from the same one".
- An ask is one plain question, with no hedge on the end: "if one is needed", "if that helps", "if
  you think so".
- A thanks line is short and never restates what they wrote: "Thanks for sending that through.",
  never "Thanks for explaining how the pricing works."
- A quick note of about 80 words or fewer ends after the last point, with no sign-off, in a new
  thread too: the executives left 48 of 80 unsigned.
- Register follows the stakes. A dispute over money or a contract, or a promise not kept, goes
  more formal: fewer contractions, "I would like", "Regards", and none of habits 10 and 11. A quick
  note stays casual.
- Warm in proportion to the reader. To a partner contact, or anyone after a call or a favour, one
  warm line that a person means: "Good to chat this morning.", "Thanks for jumping on this so
  quickly.", "Enjoy your weekend." (only on a Thursday or Friday). To someone senior inside the
  company, the warmth is in the thanks to whoever did the work, not in a pleasantry. Never two warm
  lines, and never "I hope this finds you well".

## 3. Borrow sentences people actually sent

Over about 30 words. The bank holds a couple of hundred sentences from real people's own emails, each filed under
its job: open, event, cause, impact, done, next, pointer, ask, offer, pushback, thanks, close.
Placeholders such as <name>, <company>, <product>, <amount>, <date> and <link> mark what to fill
in. A borrowed sentence carries the unevenness a model will not write on purpose; it is the only
change in 25 rounds that moved long emails (+6.1 over the version without it). The bank is
real people's mail, so it is never kept with this skill: it lives at
`~/.config/human-language/bank.json`, or wherever `HUMAN_LANGUAGE_BANK` points. When `bank.py`
says there is no bank, skip this section and offer once to build one from the person's own sent
mail (section 8).

1. Write down the jobs this email needs, in the order you would tell it.
2. For each job, run `python3 bank.py <job>`. It prints five sentences in random order. Take the
   first one that can carry one of this email's facts.
3. Borrow at least four over about 120 words, and at least one under that. Use each as written,
   changing only placeholders, names, nouns, numbers, dates and products so it states this
   email's fact. Keep its word order, connectives and length, also where you would say it more
   briefly.
4. A borrowed sentence never brings a fact, name, number or promise of its own. If it cannot carry
   this email's fact without one, take the next candidate.
5. Write the other sentences yourself and join them to the borrowed ones in as few words as you
   can.
6. While drafting, wrap each borrowed sentence in [[ ]]. The overlap.py rewording and the
   cold-read fixes never reword anything inside [[ ]], and section 1 applies inside it only for
   dashes. Remove the brackets before showing the draft.

## 4. Draw three habits

Run `python3 -c "import random; print(sorted(random.sample(range(1, 14), 3)))"` and use those
habits. Skip a number that does not fit this email; if fewer than two fit, run it again. A habit
never adds a fact: no call, @mention or bracket the facts do not support. A greeting or sign-off
habit replaces the calling skill's greeting or sign-off.
1. A reply to a message that gave you something (an answer, a fix, a favour) opens "Thanks
   <name>." and goes straight to the point, with no "Hi". Never thank someone for asking.
2. "Hi <name>." with a full stop, and the first sentence on the same line.
3. One sentence with the subject left off: "Will send it Friday.", "Have checked with <name>."
4. One everyday abbreviation inside a sentence, never as its first word with a comma: FYI, BTW,
   ASAP, 1:1, BAU.
5. Dates and times as people type them: "22/7", "8:30am", "11am Sydney time".
6. The first line points back to the last conversation: "In our 1:1 yesterday", "I tried to call
   earlier."
7. A statement checked with a question mark: "I assume you mean AEST?"
8. One slash pair: "client/vendor", "if/how".
9. Two to four words in brackets after a name, saying what it is: "(a payments provider)".
   Never a clause, and never a fact squeezed in.
10. One plain Australian word where it fits: sort, sorted, all good.
11. A sender who says it, to a contact they know: "mate" once.
12. Hand a question or an action to someone on the thread with an @mention: "@<name> can you
    check?", "@<name> will send it across."
13. A sender who writes it: "&" once, between two things that go together ("sales &
    marketing").

## 5. Cold read

**Over about 60 words:** send it to a cold read: a fresh subagent that has not seen the notes,
the rules or the drafting, and scores how likely a person typed it. Under 85, rewrite the sentences
it quotes, keeping every fact, and send it again. Stop after three reads and keep the version that
scored highest. Check each finding yourself before applying it, and never let a fix change a fact.

Use the client's own way to start a subagent (in Claude Code, the Agent tool), with a different
model from the writer's when the client offers one, since another model catches the writer's
habits better. The reader is read-only and gets only the draft, the message it replies to, and
this brief, with `<who>` as the sender's role and reader ("a CTO to the CEO", "a COO to an
outside partner"):

```
Do this yourself. Read-only review: do not edit or create files, and do not look anything up.

Below is one work email from <who>. Some emails like it are typed by a busy executive and some are
written by an AI model. Read it cold and judge it on its own.

Report:
- p_human: 0 to 100, how likely a person typed it.
- Every phrase that suggests an AI wrote it, quoted exactly, with the tell named: staged contrasts,
  triads, matching sentence shapes, filler openers or closers, stock AI words, dashes, stacked
  hedges, a closing line that repeats the point, a sentence that adds nothing, wording that reads
  like a summary of notes, and prose so even and complete that no person would bother.
- For each, a plainer version that keeps the facts.
At most 10 findings, strongest first. Then exactly one final line: P_HUMAN: <number>

<the message it replies to, if any>

<the draft>
```

When the client cannot start a subagent, skip the cold read and say so in the output line.

## 6. Output

Under the draft, one line: the habits used by number ("Habits: 3, 8, 10", or "plain"), how many
sentences were borrowed, and the last P_HUMAN (or "not run" under 60 words, or with no
subagent).

## 7. Changing this skill

Test a change as a one-change variant of this version, rated against it and the real emails in the
same round: one email per call, 3 drafts per case for all 10 cases. A difference under about 3 points on
short or 4 on long is noise. Never change a rule on one draft's feedback.

## 8. Build a bank from the person's own mail

Only when the person asks, or says yes to the one offer in section 3. It reads their mail, so say
what it does and get their go-ahead first. Without a bank the skill still works, on sections 1, 2
and 4.

1. Ask which tool to read with: whatever Outlook, Teams, Gmail or Slack connector the client has.
   Read only; never send, draft, move or mark anything.
2. Read about 50 of their sent emails and 50 of their sent chat messages, oldest first, sent
   before 2023 where the mailbox goes back that far, since later mail is more and more likely to
   have been written with AI. Fill up from 2023 and 2024 only if that is too few, and never from
   2025 on. Skip any they ask to leave out, and any that read as written with AI (bold labels,
   tidy lists, heavy dashes).
3. From their own text only (not quoted replies, signatures or forwarded chains), pick sentences of
   5 or more words that do one job: open, event, cause, impact, done, next, pointer, ask, offer,
   pushback, thanks, close. Take 10 to 30 per job.
4. Anonymise each as you take it: every person's name becomes <name>, every company, client or
   vendor <company>, every product or system <product>, and anything still identifying a person
   or a deal goes. Leave out anything about health, HR, pay, legal matters or someone's personal
   life.
5. Pipe them in as JSON pairs: `echo '[["ask","Can you send the <company> invoices by Friday?"]]' |
   python3 bank.py add`. It turns links, amounts, dates and dashes into placeholders, drops
   sentences with an email address or phone number, adds to any bank already there, and keeps the
   file readable only by the person.
6. Show the person 10 sentences at random from the bank and the count per job, and tell them where
   the file is, so they can read or delete it.
