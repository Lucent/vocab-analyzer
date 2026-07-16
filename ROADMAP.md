# Roadmap

Scoring changes to better reward high vocabulary and punish nonsense. MTLD is
purely a repetition metric: word salad maxes it, erudite-but-focused writing
scores mid. Add a rarity axis and a coherence gate rather than tuning MTLD.

## Reward high vocabulary

- **Mean word rarity.** Average Zipf frequency of content lemmas via the
  `wordfreq` package (the TAALES approach). Directly rewards "perspicacious"
  over "smart." Highest-value addition — it's the axis MTLD can't see.
- **Loosen the OOV filter.** `is_oov` currently drops every token outside the
  lg model's vector table, which kills arcane-but-real vocabulary along with
  usernames and typos. Keep OOV tokens that are lowercase, alphabetic, and
  present in a `wordfreq` dictionary lookup.
- **Blend indices.** Rank on a z-scored average of MTLD + HD-D + mean rarity
  instead of raw MTLD (HD-D is harder to game with bursty posting). Show the
  components as leaderboard columns like the Substack view already does.

## Punish nonsense

Cheapest first; all work with what's already installed:

- **Function-word ratio band.** Natural English runs ~40–60% function words;
  rare-word spam runs far below. One counter in `preprocess_text`, penalize
  outside the band.
- **Bigram-repeat sanity check.** Real writing reuses collocations; word salad
  almost never repeats a bigram. Bigram TTR ≈ 1.0 with sky-high unigram
  diversity → flag or dampen.
- **Local semantic coherence.** Mean cosine similarity between consecutive
  sentences using en_core_web_lg's vectors. Word salad ≈ 0, slogan-hammering
  ≈ 1, good writing sits between — score it as a band, not a monotone reward.
- **Perplexity under a language model.** Gold standard, but bundling even a
  small KenLM adds real image weight. Hold in reserve; the checks above catch
  the same offenders for free.

## Plan

1. Add `wordfreq`; route the OOV filter through it.
2. Put mean-Zipf rarity on the leaderboard next to MTLD.
3. Gate scores with the function-word and bigram checks, shown as a visible
   flag rather than a silent penalty.
4. Prototype against the saved dumps in `data/account_dumps` to preview the
   reshuffle before committing to weights.

Recalibration invalidates comparisons with existing cached scores. Dumps exist
for only a handful of accounts, so ship new measures as a fresh column (or a
versioned cache entry), not a rescore of old data.
