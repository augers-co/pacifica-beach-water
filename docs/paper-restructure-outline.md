# Outline for restructuring the paper

Agreed 12 December 2026 and carried out the same day. The draft before the restructure is kept in `docs/paper-archive/`.

**Decisions made:** the source material is Appendix F, with a short section in the Discussion placed before the open questions; "Where on the beach" and the pass-mark result stay in the body; "In plain terms" summaries open the appendices only; no word target, the aim being the clearest and most accurate paper that is as short as it can be; Figure 5 was kept whole in Appendix F and the body uses the table of the two ocean sampling places.

**Aim.** Let a reader judge the forecast tool from a short body, and keep the question of where the pollution comes from separate from it.

**Size.** The paper is about 14,200 words now. The body below would be about 4,500. No finding, number or term changes. Section, table and figure numbers all would.

## The body

**Abstract** (about 200 words; 410 now)
- What the tool is, its two inputs, how it did against existing guidance, that it does not meet the published pass mark, and what it does not say.
- The "why and for whom" sentences move to Background.

**1. Background** (about 700 words)
- Why forecast here, and for whom. *From the Abstract and Section 1.*
- What exists already, and the four things this paper does differently. *From Section 1.*
- The beach and the three groups that test it. *From the start of Section 2.*
- One sentence on more data and new tools making this possible.
- A closing paragraph: how the paper is organised, including the appendices.

**2. Methods** (about 1,000 words; Sections 2 and 3 are 4,200 now)
- The tests used and the fail limit. *From Section 2.*
- The two inputs, rain and the ground index, with Figure 1. *From Section 2.*
- The equation, the grid of example chances (Table 2) and the four levels (Table 3). *From 3.1.*
- How the inputs were chosen, in three sentences. *From 3.2.*
- The main test, with its diagram (Figure 3), and one sentence on the second test. *From 3.3.*
- What the forecast was compared with. *From 3.4.*
- The five assumptions. *3.5, unchanged.*
- One paragraph on the use of AI, pointing to Appendix E.

**3. Results** (about 900 words; Section 4 is 3,500 now)
- The headline comparison with existing guidance (Table 4). *From 4.1.*
- Whether the stated chances matched what happened (Figure 4). *From 4.4.*
- The published pass mark, which the model does not meet. One paragraph. *From 4.5.*
- Tests after the fitted record (Table 10). *From 4.6.*
- Two sentences each on: one model for two groups (*4.2*) and nothing else tried improving it (*4.3*).

**4. Discussion** (about 1,300 words; Section 5 is 3,500 now)
- What the results mean for someone going in the water. *5.1, unchanged.*
- Where on the beach, with the two ocean sampling places (Table 11). *5.3, shortened.*
- Limitations. *5.4, unchanged.*
- Open questions and future work. *5.5, trimmed.*
- What the pattern suggests about sources: one short paragraph, pointing to the fuller account.

**5. Conclusion** (about 250 words). *Section 6, shortened.*

**Acknowledgements, data and code, references, notes.** As now.

## The appendices

- **A. The data in detail.** The eras and why the model starts in 2022 (Table 1, Figure 2), when results are published, how the ground index is calculated. *Rest of Section 2.*
- **B. The model in detail.** How the weights were fitted, the software, their uncertainty, and the two patterns behind them (Tables 7 and 8). *Rest of 3.1 and 4.4.*
- **C. Choosing inputs, and what else was tried.** The adoption rule, the automatic selection, the 38 single measures (Table 5), leads for later (Table 12). *3.2, 4.3, part of 5.5.*
- **D. The tests in detail.** Each year predicted from the others (Table 6), the forward-in-time test, the conditions for combining two groups, the pass mark worked through (Table 9). *Rest of 3.3, 4.2, 4.5.*
- **E. Use of AI tools.** *The current section, in full.*

## The source material

*Section 5.2, 1,800 words: the four links, the creek counts, the human-marker results, Figure 5a.*

Two options:
1. **A separate companion note** on the creek data. It can change as more results arrive while the paper stays fixed to the model.
2. **Appendix F** of this paper.

Figure 5 would be split either way: the ocean panel stays with "Where on the beach", the creek panel goes with the source material.

## Decisions for you

1. Source material: companion note or appendix? *My lean: companion note.*
2. "Where on the beach" in the body or an appendix? *My lean: body. It is something a beachgoer can use.*
3. The pass-mark result in the body? *My lean: yes, one paragraph. A critical reader will look for it.*
4. Keep an "In plain terms" summary at the top of each body section? *My lean: yes.*
5. Is about 4,500 words the right size for the body?

## Order of work, once the outline is agreed

1. Move text into the new structure, cutting only repetition. Log anything cut in `docs/removed-from-paper.md`.
2. Rebuild the reading copy for your read.
3. Independent check of every number, reference and cross-reference.
4. Then the live tool and the repository description.
