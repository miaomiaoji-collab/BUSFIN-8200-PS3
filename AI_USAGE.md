# AI Usage Summary

This document is a factual summary of AI use for BUSFIN 8200 Problem Set 3. It is based on `AI_INTERACTIONS.md`, the Git commit history, and the differences between the recorded pre- and post-interaction snapshots. Where the repository does not establish a fact, the entry states that it is not shown in the available record.

## Summary table

| Problem-set item | AI interactions | Main types of AI assistance |
|---|---:|---|
| Q1(e) | 1 | Empirical coding; code debugging; formatting or translation; output validation |
| Q1-Q3 handwritten solutions | 1 | Formatting or translation; notation transcription; document validation |
| Q2(e) | 2 | Math and economic-reasoning review; empirical-design review; empirical coding; code debugging; output validation |
| Q4(a) | 5 | Math review; empirical coding; code debugging; numerical-method specification and diagnosis; formatting or translation; output validation |
| Q4(b)-Q4(c) | 1 | Empirical coding; code debugging; formatting or translation; numerical and output validation |
| Homework 3 report assembly | 1 | Code debugging; formatting or translation; path and build validation |
| Final AI-usage summary | 1 | Documentation and Git traceability |
| **Total** | **12** | |

## Q1(e)

### 2026-12-04T00:46:49-05:00 - PCA factors and regressions

1. **Purpose:** Implement the student's specification for the first three principal components of the 25 size-and-book-to-market portfolio excess returns, normalize them to market-factor volatility, estimate market and Fama-French three-factor regressions with Newey-West inference, and create two LaTeX tables.
2. **Work before AI:** At pre-interaction commit `3a263dc7a4f1534511b61784558d3c79bf3cc725`, `spec/q1.md`, the 25-portfolio data, and the Fama-French factor data existed. No Q1(e) implementation or result tables existed.
3. **AI assistance:** The assistant identified that the PCA eigenvector signs were not reproducibly defined and waited for the student to choose a convention. After the student selected the rule that the largest absolute loading of each eigenvector is positive, the assistant added that rule to the specification and implemented the PCA construction, volatility normalization, regressions, residual-specific Newey-West inference, validation checks, and table generation. It independently reproduced the PCs and regressions and inspected the tables.
4. **AI modifications:** Modified `spec/q1.md`; added `code/q1_e.py`, `results/q1e_market_regressions.tex`, and `results/q1e_ff3_regressions.tex`; appended the interaction record to `AI_INTERACTIONS.md`.
5. **Substantive decisions:** The student selected the eigenvector sign convention. The implementation used covariance divisor `T`, which does not affect the reported normalized PCs or regression results when used consistently. No economic motivation or conceptual-limitation discussion was generated.
6. **State after AI:** Post-interaction commit `9025bf8d5c6999ada81e17a7904b6f4498aaf768` contained the updated specification, executable Q1(e) code, two compiled and visually checked LaTeX result tables, and the audit entry.
7. **Subsequent student work:** Before the next AI interaction, the Git history shows a further change to `spec/q1.md` and the addition of `spec/q4.md`; the available record does not establish the authorship or purpose of the additional Q1 specification change beyond the diff itself.
8. **Type of AI use:** Empirical coding; code debugging; formatting or translation; output and reproducibility validation.

## Q1-Q3 handwritten solutions

### 2026-12-04T22:04:16-05:00 - LaTeX transcription

1. **Purpose:** Convert the student's handwritten Q1-Q3 solutions into a separate standalone LaTeX file for each question while correcting grammar and clear subscript or timing-notation errors.
2. **Work before AI:** At pre-interaction commit `4298df934481df1f93e4e30009efad9f27149217`, `Handwritten_Q1+2+3.pdf` contained handwritten answers for Q1(a)-Q1(d), Q2(a)-Q2(d), and Q3(a)-Q3(e). No corresponding files existed under `tex/`.
3. **AI assistance:** The assistant transcribed the handwritten work, regularized grammar and clear notation against the assignment, preserved the student's substantive reasoning, compiled all three documents, and rendered and visually inspected every page. It did not invent answers for the absent Q1(e) or Q2(e) sections.
4. **AI modifications:** Added `tex/question1.tex`, `tex/question2.tex`, and `tex/question3.tex`; appended the interaction record to `AI_INTERACTIONS.md`.
5. **Substantive decisions:** None. The work was limited to transcription, grammar, notation, and document formatting; no missing derivation or answer was generated.
6. **State after AI:** Post-interaction commit `2ec7c2225dbaace272cc91004dd82bb161ccada2` contained the three standalone LaTeX documents and the audit entry. The exact repository copies compiled without warnings to 4, 4, and 5 pages, respectively.
7. **Subsequent student work:** No project-file change is shown before the pre-interaction snapshot for the final AI-usage summary.
8. **Type of AI use:** Formatting or translation; notation transcription; document validation.

## Q2(e)

### 2026-12-03T22:07:33-05:00 - Specification review

1. **Purpose:** Review the student's ICAPM-factor SDF specification and identify errors, omissions, or unresolved empirical choices before implementation.
2. **Work before AI:** At pre-interaction commit `1b838663ed2fa18f254ed6507eac91496a856687`, `spec/q2.md` and `data/ICAPMfactors_2024.csv` existed, but there was no Q2(e) implementation or result table.
3. **AI assistance:** The assistant verified the stated SDF normalization and closed-form coefficient formula, inspected the factor data, and identified that the Newey-West estimating equations, joint estimation uncertainty, bandwidth rule, kernel, centering, prewhitening, rounding, and finite-sample conventions were insufficiently specified. It also identified missing unit and data-validation statements, clarified the distinction between unscaled coefficient t-statistics and volatility-scaled displays, and noted that the required economic interpretation should remain student-written.
4. **AI modifications:** Appended the interaction record to `AI_INTERACTIONS.md`. No specification, code, data, result, or answer file was changed.
5. **Substantive decisions:** The assistant recommended that the student specify a complete Newey-West procedure and a joint-moment inference formulation, document factor orientation and sign predictions, and add data units and validation rules. It did not choose or implement those empirical decisions.
6. **State after AI:** Post-interaction commit `82c7a03959f25ab9cb7961c29e40f5633f35fa8a` differed from the pre-interaction snapshot only by the appended audit entry.
7. **Subsequent student work:** Before the next AI interaction, `spec/q2.md` was revised to resolve the identified empirical-design details.
8. **Type of AI use:** Math review; economic-reasoning review; empirical-design and specification review.

### 2026-12-03T23:10:43-05:00 - ICAPM-factor SDF implementation

1. **Purpose:** Implement the revised Q2(e) specification, estimate the ICAPM-factor linear SDF, calculate joint-moment Newey-West GMM inference, and produce a LaTeX results table.
2. **Work before AI:** At pre-interaction commit `5340dfbe22af1c96ebade56b7d5bce3ac0f1038d`, the revised `spec/q2.md` fixed the sample, units, validation rules, covariance convention, joint four-moment GMM system, bandwidth-selection series, autocovariance divisors, Bartlett weights, rounding, and no-prewhitening convention. The factor data existed, but no Q2(e) script or result table existed.
3. **AI assistance:** The assistant implemented data validation, the closed-form SDF estimator, four sample moments, the analytical GMM derivative, the specified Newey-West bandwidth and HAC matrix, just-identified GMM covariance, slope standard errors and t-statistics, volatility-scaled coefficients, and the LaTeX table. It corrected two mechanical LaTeX-string formatting errors and independently reproduced the estimator, derivative, bandwidth, HAC matrix, and inference.
4. **AI modifications:** Added `code/q2_e.py` and `results/q2e_icapm_estimates.tex`; appended the interaction record to `AI_INTERACTIONS.md`.
5. **Substantive decisions:** None. The implementation followed the student's revised empirical specification and generated no economic interpretation.
6. **State after AI:** Post-interaction commit `392a6474bf032974d3b83f76eecff023131e7d8f` contained the code, checked LaTeX table, and audit entry. The 1,164-month implementation produced the recorded SDF estimates and a selected Newey-West bandwidth of 10.
7. **Subsequent student work:** Before the next AI interaction, the Git history shows a further revision to `spec/q2.md`, addition of Q1 data and `spec/q1.md`, and commit `915ce59539841355728e4a74d7d0bc2aba90d6ae` labeled `Revise Q2(e) data specification`.
8. **Type of AI use:** Empirical coding; code debugging; output and reproducibility validation.

## Q4(a)

### 2026-12-04T18:34:54-05:00 - Initial numerical solution

1. **Purpose:** Add reproducible numerical settings to the student's Q4(a) specification, solve the Campbell-Cochrane price-dividend functional equation, test numerical stability, and generate the requested figure.
2. **Work before AI:** At pre-interaction commit `3cc3a9796476a2524a1625d2bffa75909e4b50af`, `spec/q4.md` existed but did not fix the state-grid lower bound and size, quadrature node count, out-of-grid continuation rule, or refinement criterion. No Q4(a) solver or figure existed.
3. **AI assistance:** The assistant proposed baseline and refined grids and quadrature, endpoint continuation, convergence, and stability settings. After the initial absolute refinement threshold proved inappropriate for the scale of the P/D function, it proposed a relative criterion; the student accepted it. The assistant added the accepted procedure to the specification, implemented the solver and correlated product Gauss-Hermite integration, generated the figure, and performed independent residual, stability, syntax, and visual checks.
4. **AI modifications:** Modified `spec/q4.md`; added `code/q4_a.py` and `results/q4a_pd_ratio.pdf`; appended the interaction record to `AI_INTERACTIONS.md`.
5. **Substantive decisions:** The assistant suggested the grid, quadrature, boundary, convergence, and refinement settings. The student explicitly accepted the relative stability criterion after the scale problem with the initial absolute threshold was reported.
6. **State after AI:** Post-interaction commit `1685da986c960e7c8647e980b83a79fbefd5321b` contained the numerical specification, solver, one-page figure, and audit entry. The baseline and refined solutions converged and passed the accepted `1e-4` full-grid relative criterion.
7. **Subsequent student work:** Before the next interaction, `campbell-cochrane_1999JPE.pdf` was added to the repository for reference.
8. **Type of AI use:** Empirical coding; code debugging; numerical-method specification; formatting or translation; numerical and output validation.

### 2026-12-04T18:59:15-05:00 - P/D magnitude diagnosis

1. **Purpose:** Diagnose why the implemented P/D function was substantially above Figure 3 of Campbell and Cochrane (1999), including after division by 12.
2. **Work before AI:** At pre-interaction commit `6c2cf3d5db1e50920796a3a865f910bcdf1cc394`, the initial Q4(a) specification, solver, and figure existed, and the Campbell-Cochrane paper had been added to the repository.
3. **AI assistance:** The assistant audited the calibration, timing conversions, pricing kernel, state transition, correlated quadrature, interpolation, and iteration. Controlled numerical comparisons showed that the annual-dividend unit conversion explained part of the discrepancy and that the lower-endpoint continuation rule created a dominant positive self-loop. A diagnostic zero continuation value below the grid produced a steady-state annual-dividend P/D near 17.60 and a shape close to Figure 3.
4. **AI modifications:** Appended the interaction record to `AI_INTERACTIONS.md`. A temporary diagnostic script was used outside the repository; no Q4(a) specification, solver, or result file was changed.
5. **Substantive decisions:** The assistant recommended zero continuation below the lower grid bound, retaining the monthly P/D internally for later questions, and dividing by 12 only for the Figure 3 comparison. These recommendations were not implemented in this interaction and remained subject to the student's decision.
6. **State after AI:** Post-interaction commit `2071b97232c4585e4c1f1eab27e2c6a5aca0550d` added only the audit entry; the initial Q4(a) implementation and figure remained unchanged.
7. **Subsequent student work:** No project-file change is shown before the next pre-interaction snapshot.
8. **Type of AI use:** Math review; empirical coding; code debugging; numerical-boundary and unit diagnosis.

### 2026-12-04T19:17:46-05:00 - Revised boundary and comparison specification

1. **Purpose:** Add the student's approved lower-boundary, unit-display, reference-source, and stability decisions to the Q4(a) specification.
2. **Work before AI:** At pre-interaction commit `39087e07c54219be8afa97bda37579d100e3dbc7`, the initial solver and figure were unchanged from the prior interaction, and the diagnostic recommendations had not yet been added to `spec/q4.md`.
3. **AI assistance:** The assistant quantified refinement error over the meaningful Figure 3 comparison range, proposed evaluating relative stability over `S >= 0.004` with a `5e-4` threshold, and recorded the student's approval. It revised the specification to use zero continuation below the state grid, preserve monthly P/D internally, divide by 12 only for the Q4(a) figure, retain the upper endpoint rule, and treat the paper only as a visual reference while the assignment equations and calibration remained authoritative.
4. **AI modifications:** Modified `spec/q4.md`; appended the interaction record to `AI_INTERACTIONS.md`. No solver or figure was changed.
5. **Substantive decisions:** The assistant had suggested the lower-boundary and display changes in the preceding diagnosis and suggested the exact restricted-range stability rule in this interaction. The student explicitly accepted those choices and clarified the reference status of the paper.
6. **State after AI:** Post-interaction commit `f109fdcc1c0756706eba156640f5691b6fc96cd9` contained the revised specification and audit entry, while the implementation still reflected the earlier rules.
7. **Subsequent student work:** No project-file change is shown before the next pre-interaction snapshot.
8. **Type of AI use:** Formatting or translation; numerical-method and output specification.

### 2026-12-04T19:26:56-05:00 - Revised solver and figure

1. **Purpose:** Implement the approved revised Q4(a) specification after confirming that the prior solver and figure had not yet been updated.
2. **Work before AI:** At pre-interaction commit `d94393bcd0edfc80a9ca26ae2327011c04eb628f`, `spec/q4.md` contained the revised lower-boundary and display rules, but `code/q4_a.py` and `results/q4a_pd_ratio.pdf` still used the prior lower-endpoint continuation, full-grid `1e-4` check, and monthly-scale display.
3. **AI assistance:** The assistant updated the interpolation and callable solution to return zero below the grid, implemented the accepted `S >= 0.004` relative stability test, preserved the monthly internal solution, converted only the figure display to an annual-dividend basis, regenerated the figure, and repeated convergence, residual, positivity, syntax, diff, and visual checks.
4. **AI modifications:** Modified `code/q4_a.py` and `results/q4a_pd_ratio.pdf`; appended the interaction record to `AI_INTERACTIONS.md`.
5. **Substantive decisions:** None. The implementation followed the student's approved specification without adding a new empirical or numerical choice.
6. **State after AI:** Post-interaction commit `e45ace1800e37ad888c295fd929b101fe3d2ace5` contained the revised solver and figure. The annual-dividend P/D at the steady-state surplus ratio was approximately 17.6032, and the approved comparison-range stability criterion passed.
7. **Subsequent student work:** No project-file change is shown before the next pre-interaction snapshot.
8. **Type of AI use:** Empirical coding; code debugging; formatting or translation; numerical and output validation.

### 2026-12-04T19:38:35-05:00 - Numerical-results extraction

1. **Purpose:** Provide factual numerical results from the finalized Q4(a) solution for the student to use while writing their own report analysis.
2. **Work before AI:** At pre-interaction commit `a5a91c914950a615d7184b9f635eed7523613146`, the finalized Q4(a) specification, solver, and figure already existed and passed the approved stability check.
3. **AI assistance:** The assistant reran the baseline and refined solutions and extracted calibration values, grid endpoints, convergence statistics, stability statistics, steady-state values, extrema, representative state values, and monotonicity. It independently rechecked selected functional-equation residuals and did not generate economic interpretation or report prose.
4. **AI modifications:** Appended the interaction record to `AI_INTERACTIONS.md`. A temporary extraction script was used outside the repository; no specification, solver, result, or report file was changed.
5. **Substantive decisions:** None. No new model, numerical-method, or interpretation choice was introduced.
6. **State after AI:** Post-interaction commit `dc47b197c6acf264dedc2f97d4a86e8a025181fe` added only the audit entry; the finalized Q4(a) files remained unchanged.
7. **Subsequent student work:** Before the Q4(b)-Q4(c) interaction, `spec/q4.md` was revised to add the later parts' empirical design.
8. **Type of AI use:** Empirical coding; numerical-results extraction and validation.

## Q4(b)-Q4(c)

### 2026-12-04T20:13:41-05:00 - Expected returns and simulation

1. **Purpose:** Implement the student's specifications for expected log equity returns and a seeded long simulation, including the requested figure and LaTeX results table.
2. **Work before AI:** At pre-interaction commit `8b76ed4e9152797222abf618a6f8541d9dd8a457`, the finalized Q4(a) implementation existed and `spec/q4.md` contained Q4(b)-Q4(c) designs, but no Q4(b) or Q4(c) scripts or outputs existed. The simulation seed was fixed, but the NumPy generator, standard-deviation divisor, and a useful displayed state range were not fully specified.
3. **AI assistance:** The assistant identified those ambiguities and recommended `numpy.random.default_rng(42)`, population standard deviation with `ddof=0`, and a Q4(b) display restricted to `S >= 0.004` while retaining full-grid calculations; the student accepted them. It updated the specification, implemented expected-return quadrature and the risk-free rate, implemented the 500,000-month seeded simulation and annual aggregation, generated the figure and table, corrected one mechanical NumPy keyword error, and independently validated the calculations and outputs.
4. **AI modifications:** Modified `spec/q4.md`; added `code/q4_b.py`, `code/q4_c.py`, `results/q4b_expected_returns.pdf`, and `results/q4c_simulation.tex`; appended the interaction record to `AI_INTERACTIONS.md`.
5. **Substantive decisions:** The assistant suggested the random-number generator, `ddof=0`, and displayed Q4(b) range; the student explicitly accepted all three. No economic interpretation was generated.
6. **State after AI:** Post-interaction commit `acc536cc815693d1111b6fb535a2183f17d2fc9c` contained the completed specification, scripts, validated figure, LaTeX table, and audit entry. The recorded simulation used 41,666 complete years and reported a mean annual log excess return near 5.958%, population volatility near 18.142%, and their ratio near 0.328.
7. **Subsequent student work:** Before the next AI interaction, `Handwritten_Q1+2+3.pdf` was added to the repository.
8. **Type of AI use:** Empirical coding; code debugging; formatting or translation; numerical and output validation.

## Homework 3 report assembly

### 2026-12-04T22:49:07-05:00 - Result paths and full-report compilation

1. **Purpose:** Update the master Homework 3 TeX document so generated tables and figures are loaded from `results/`, then compile the corresponding PDF.
2. **Work before AI:** At pre-interaction commit `00927c45a54c8d26de8f7d0a59bc314aa3f575a2`, `Asset_Pricing_HW_3_Solutions.tex` and an existing compiled PDF were present. The TeX file referenced six generated tables and figures by bare filenames even though those files were stored under `results/`.
3. **AI assistance:** The assistant prepended `results/` to all six `\input` and `\includegraphics` paths, compiled the full report twice in a clean build directory, checked that cross-references resolved, rendered all 20 pages, and visually inspected every page for missing inserts, clipping, overlap, and legibility. It reported the remaining pre-existing overfull-line warnings but found no visible page-boundary clipping.
4. **AI modifications:** Modified `Asset_Pricing_HW_3_Solutions.tex` and regenerated `Asset_Pricing_HW_3_Solutions.pdf`; updated `AI_USAGE.md`; appended the interaction record to `AI_INTERACTIONS.md`. No solution, specification, code, data, or generated result file under `results/` was changed.
5. **Substantive decisions:** None. The path edits and compilation procedure were mechanical report-assembly choices and did not alter mathematical, economic, or empirical content.
6. **State after AI:** The post-interaction state contains the corrected six result paths, a successfully compiled 20-page letter-size PDF with resolved cross-references, this updated summary, and the new append-only interaction record.
7. **Subsequent student work:** Not shown in the available record because this is the latest recorded interaction at the time this summary was updated.
8. **Type of AI use:** Code debugging; formatting or translation; path consistency, build validation, and visual output validation.

## Final AI-usage summary

### 2026-12-04T22:14:32-05:00 - Creation of `AI_USAGE.md`

1. **Purpose:** Create the final factual AI-usage summary required for Problem Set 3, using the Homework 2 summary as a formatting model.
2. **Work before AI:** At pre-interaction commit `7eff0c26e8b6b43278bd5b86ab944327331df600`, `AI_INTERACTIONS.md` contained 10 append-only entries and the Git history contained their pre- and post-interaction snapshots. `AI_USAGE.md` did not exist, and the working tree was clean.
3. **AI assistance:** The assistant read the governing policy, inspected the Homework 2 summary format, parsed every Problem Set 3 interaction entry, reviewed the chronological Git history and relevant pre/post diffs, counted and classified the interactions, and organized this evidence-based summary first by problem-set item and then chronologically.
4. **AI modifications:** Created `AI_USAGE.md` and appended a new standalone entry for this interaction to `AI_INTERACTIONS.md`. No solution, specification, code, data, generated empirical result, or report file was changed.
5. **Substantive decisions:** None. The assistant summarized the repository evidence without evaluating policy compliance or inferring unsupported student reasoning.
6. **State after AI:** The post-interaction state contains this summary and the new append-only interaction record; all previously existing project files and prior interaction text remain unchanged.
7. **Subsequent student work:** Before the next interaction, the student added `Asset_Pricing_HW_3_Solutions.tex` and an existing compiled `Asset_Pricing_HW_3_Solutions.pdf` to the repository.
8. **Type of AI use:** Other - documentation, audit summarization, and Git traceability.
