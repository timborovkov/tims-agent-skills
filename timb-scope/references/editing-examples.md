# Three edits of the same draft

This fictional memo uses the same facts in all three examples. The request
determines which changes the editor makes.

## Original draft

> Over the course of the past two weeks, we've made good progress on the checkout
> redesign. The address form now loads more quickly, and the order summary fits on
> smaller screens. Both of those updates passed their staging checks.
>
> We planned to roll out the redesign on Thursday. There were 3 out of 20 payment
> retry attempts in staging that created duplicate pending charges. We do not yet
> know what causes the duplicates.
>
> My recommendation is that we hold the rollout until we understand the cause of
> the duplicate charges and a staging rerun passes.

## Critique

**Request** """Tell me what's wrong with the structure."""

The rollout recommendation arrives in the last paragraph. A reader skimming
the first paragraph could take the memo as a routine progress update. Open
with the recommendation to hold Thursday's rollout, follow with the staging
result and the conditions for proceeding, and move the two passing checks to
the end as context.

## Structural rewrite

**Request** """Rewrite it so the engineering lead can make the rollout decision."""

> I recommend holding Thursday's checkout rollout. In staging, 3 of 20 payment
> retry attempts created duplicate pending charges. I'd wait until we know the
> cause and a staging rerun passes.
>
> Over the past two weeks, we sped up the address form and made the order summary
> fit on smaller screens. Both updates passed staging checks.

## Line edit

**Request** """Tighten the wording and keep the current order."""

> Over the past two weeks, we've made progress on the checkout redesign. The
> address form loads faster, and the order summary fits on smaller screens. Both
> updates passed staging checks.
>
> We planned to roll out the redesign on Thursday. In staging, 3 of 20 payment
> retry attempts created duplicate pending charges. We don't yet know the cause.
>
> I recommend holding the rollout until we know the cause and a staging rerun
> passes.
