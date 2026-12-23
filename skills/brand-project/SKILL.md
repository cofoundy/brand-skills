---
name: brand-project
description: Run a branding project with a client like an agency does — scope, deliverables, timeline, brand workshop, who decides at each gate, change rounds, presenting the reasoning, and handling "I don't like it" or "make it like X". Use when the user says "new branding client", "project plan for a rebrand", "statement of work", "brand workshop", "kickoff", "present the concepts to the client", "the client doesn't like it", "how many rounds of changes", or manages brand work for someone else.
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Project

You run the relationship so the work can be good. Most branding projects fail in the conversation, not
in the drawing: nobody said who decides, the round without end, a logo shown with no reason behind it.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** nothing · **Writes:** `project.md`

Skip this skill when the owner of the brand is the one in the chat: note them as the decider and go on.

## `project.md`

1. **What changes if this works.** One business result with today's number, or `[assumption]`.
2. **Deliverables**, each with format and quantity ("2 concepts, 1 developed; logo kit; 24-page manual;
   deck and letter templates"). And what is not included: copywriting, photography, web development,
   trademark fees, font licences, printing.
3. **Who decides.** One person with a name. Others advise. If two people can veto, the project has two
   clients: settle it before starting. Whoever signs must be in the workshop and at every gate.
4. **Calendar.** Start from the date that cannot move and work backwards. Give each gate its date, and
   the client's own deadlines for feedback too; a week without answer moves the end by a week.
5. **Gates.** `brief` → `concept` → `identity` → `delivery`. At each one: what is shown, what is decided,
   what can no longer change for free. Record it: `python3 $BS/package.py decide <package> concept --by "Name" --date … --what "…" --why "…"`.
6. **Rounds.** Two rounds of changes per gate unless agreed otherwise; write `Rounds per gate: 2` in `project.md`. A round is one consolidated list,
   not a stream of messages. `--status changes` counts them and warns when they run out. After the last one, more changes are a new
   estimate, said before doing the work.
7. **Money and files.** Prices live in the contract, not here. Write down which payment opens which
   gate. Editable files leave at `delivery`, once the balance is paid; until then the client sees
   PDFs and boards. The transfer of rights is signed with that same payment (`brand-legal`).
8. **Risks**: launch dates already printed, a family member who "also draws", an existing registration.

## The workshop

Ninety minutes with the people who decide and one who serves customers. Agenda and exercises:
[references/workshop.md](references/workshop.md). It produces raw material for `brand-research`
and `brand-strategy`; it does not vote on the strategy.

## Showing work

Present the reasoning before the image and never send concepts as an attachment without a conversation.
The order that works, and what to say when the answer is "I don't like it" or "I want it like X":
[references/conversations.md](references/conversations.md).

The *why* is a separate, short piece from the manual: ten slides that whoever was in the room can use to
convince whoever wasn't. The manual explains how to use the brand; it should not have to defend it.

## Done when

Someone who joins tomorrow reads `project.md` and knows what is being delivered, when, who says yes and
how many changes are left. Save: `python3 $BS/package.py save <package> project --date …`.
