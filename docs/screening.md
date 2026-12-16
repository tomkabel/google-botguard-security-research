# September 2026 pilot

The [December protocol](review-protocol.md) separates historical discovery, model screening and human review. Join corpus.csv, pilot-labels.csv and the two adjudication files on id. The extra columns preserve abstract availability and both original coding votes in the same model order as below. Empty codes are outside the 195 pilot includes. All 444 remain pending human review. The rows marked no in the abstract column form the inaccessible queue. The original model decisions and stale citation annotations are unchanged.

## Candidate identities

The six annotated IDs and an additional title match are listed below. Author, year and title were checked against the named record. The S2-to-publication links are candidate joins where no shared persistent identifier could be independently retrieved. These are crosswalks to the historical bibliography only.

| Record ID | Publication locator | Status |
|---|---|---|
| arXiv:2603.23559v2 | Chen et al., 2026, arXiv version 2 | Matched |
| arXiv:2506.05982v6 | Wu et al., 2025, arXiv version 6 | Matched |
| doi:10.1109/EuroSP.2016.37 | Sivakorn et al., 2016, Crossref | Matched |
| s2:7b39d9c82f5bf7444d8bf87d949c24293d45fce2 | Sivakorn et al., 2016, Black Hat Asia white paper | Candidate, check study overlap with EuroS&P |
| s2:a03986f4f3a8739d71b1d3269c1a2259fbaef89b | Motoyama et al., 2010, USENIX Security proceedings | Candidate, historical background in §2.1 |
| s2:ce4aacbb954ee47308e0341265c8ff1765315b4a | Teoh et al., 2025, USENIX Security presentation/teoh | Candidate |
| s2:b19c2aa855c247461d9caa48ea94b0b39d650001 | Thomas et al., 2015, WEIS, Semantic Scholar record | Unannotated title match, author and year confirmed |

On 16 December the Semantic Scholar batch API returned HTTP 429. Crossref works metadata for the 33 missing DOI abstracts returned no abstract fields. The 77 S2-only items also remain unresolved. The local retrieval cache is separate from historical screening. The following report is the original model comparison. Its spend line estimates list-rate usage.

---

# Screening of the §3.1 rerun set

- Records: 444; abstracts retrieved: 334
- Screeners: glm-5.3-flash and mistral-small-4-119b-instruct (Melious API, temperature 0, same criteria, blind to each other)
- Screener 1 includes: 192; screener 2 includes: 204; both include: 175
- Raw agreement: 0.896; Cohen's kappa: 0.79
- Disagreements for adjudication: 46
- LLM spend: €0.0897

| id | title | S1 | S2 |
|---|---|---|---|
| arXiv:2602.19514v1 | Security Risks of AI Agents Hiring Humans: An Empirical Marketplace Study | exclude: Studies agents hiring humans via marketplace; not attacks on client-side anti-automation mechanisms | include: Measures economics of bypassing anti-automation via human-hiring marketplaces. |
| arXiv:1103.6219v2 | The weak password problem: chaos, criticality, and encrypted p-CAPTCHAs | exclude: Pure proposal for password-strengthening CAPTCHA scheme; no evaluation, not anti-automation | include: Evaluates encrypted CAPTCHA mechanism for password security. |
| arXiv:1305.7485v1 | Against Spyware Using CAPTCHA in Graphical Password Scheme | exclude: CAPTCHA used for authentication against spyware, not web anti-automation | include: Evaluates CAPTCHA integration in graphical password schemes against spyware. |
| arXiv:1810.10939v3 | Evading classifiers in discrete domains with provable optimality guarantees | exclude: Adversarial ML theory against Twitter bot classifier; not client-side web anti-automation | include: Evaluates attacks evading bot detection and fingerprinting classifiers. |
| arXiv:1812.11894v1 | Accurate, Data-Efficient, Unconstrained Text Recognition with Convolutional Neural Network | include: Evaluates CNN text recognition achieving state-of-the-art CAPTCHA recognition, an automated solver attack. | exclude: Focuses on text recognition architecture, not anti-automation mechanisms or attacks. |
| arXiv:2402.06087v1 | Descriptive Kernel Convolution Network with Improved Random Walk Kernel | exclude: Graph kernel ML paper; bot detection on social graphs, not client-side anti-automation | include: Evaluates client-side bot detection via graph kernels on web data. |
| arXiv:2408.07892v4 | Personhood credentials: Artificial intelligence and the value of privacy-preserving tools  | exclude: Position paper proposing personhood credentials; no evaluation of a mechanism or attack | include: Evaluates privacy-preserving credentials for distinguishing real humans from AI agents. |
| s2:00df213d4dd7345b162902d758ac7ae7d7154d1a | Automated image based CAPTCHA solver | include: Automated image CAPTCHA solver; evaluates attack on CAPTCHA mechanism | exclude: No abstract or evaluation details provided for peer-reviewed research. |
| doi:10.1145/1772690.1772742 | Large-scale bot detection for search engines | exclude: Server-log-based search traffic bot detection, not client-side anti-automation | include: Evaluates CAPTCHA-based bot detection for search engines. |
| doi:10.1007/978-981-10-8360-0_23 | Smart Mobile Bot Detection Through Behavioral Analysis | include: Behavioral analysis for mobile bot detection fits behavioral-biometrics anti-automation mechanisms | exclude: No abstract or venue; cannot verify peer review or evaluation. |
| doi:10.1109/ACCESS.2026.3714741 | ARGUS: A Robust Guard for Mobile Crowdsensing User Registration | exclude: Mobile crowdsensing Sybil detection via battery logs, not web anti-automation | include: Evaluates behavioral biometrics (battery logs) for device Sybil detection. |
| doi:10.1109/WAINA.2016.97 | Effective CAPTCHA with Amodal Completion and Aftereffects by Complementary Colors and Diff | exclude: Pure CAPTCHA design proposal with no evaluation of mechanism or attack | include: Proposes and evaluates a novel client-side CAPTCHA mechanism. |
| doi:10.26438/ijcse/v7i3.6067 | Evaluating and Designing a Secure Text-Based CAPTCHA and Picture Password for Online Exami | include: Evaluates and designs text-based CAPTCHA security, a client-side anti-automation mechanism | exclude: Abstract describes journal scope, not specific anti-automation research or evaluation. |
| s2:28a292db1c894c95bd6597d653392d5501436511 | Shortcomings in CAPTCHA Design and Implementation: Captcha2, a Commercial Proposal | include: Analyzes CAPTCHA design flaws and proposes improved mechanism; documents anti-automation challenges | exclude: No abstract available; title suggests proposal without evaluation. |
| doi:10.5121/ijci.2026.150207 | A METHODOLOGICAL APPROACH TO CALLIGRAPHIC OBFUSCATION | exclude: Pure proposal; no evaluation of mechanism or attack | include: Proposes and evaluates calligraphic CAPTCHA mechanism against ML solvers. |
| doi:10.1088/1674-1056/adfefb | Brain-inspired memristive pooling method for enhanced edge computing | include: Evaluates ML-based CAPTCHA recognition attack achieving 92.6% accuracy | exclude: Focuses on memristive hardware for CNNs, not web anti-automation mechanisms. |
| doi:10.1109/BWCCA.2012.81 | A CAPTCHA with Tips Related to Alphabets Upper or Lower Case | exclude: Pure CAPTCHA design proposal; no evaluation of mechanism or attack described | include: Proposes and evaluates a text-based CAPTCHA mechanism. |
| doi:10.1109/ICBCTIS64495.2024.00046 | Research and Practice of Intelligent Correlation Technology for Web Attack Tracing by Inte | exclude: Fingerprinting for web attack attribution/tracing, not bot-detection or anti-automation | include: Evaluates browser fingerprinting for attacker identification in web attacks. |
| s2:60cf16e9f140c246f20b665a49a130206c81d576 | Evaluation of Ergonomically Designed CAPTCHAs using Deep Learning Technology | include: Deep learning CAPTCHA solver evaluation; automated attack on CAPTCHA mechanism | exclude: No abstract or venue; likely non-peer-reviewed or proposal. |
| doi:10.1109/ICWS72778.2026.00143 | Veriflood Attack: Exploiting Mandatory CAPTCHA Verification Into a Flooding Primitive | exclude: DoS flooding via CAPTCHA verification APIs, not client-side anti-automation or solver attack | include: Evaluates automated attack exploiting CAPTCHA verification mechanisms. |
| doi:10.1109/ICAECT63952.2025.10958889 | Enhanced Security Through Honeywords and Video CAPTCHA: An Innovative Authentication and T | exclude: Pure proposal of video CAPTCHA and honeywords; no evaluation reported | include: Evaluates video click-based CAPTCHA for bot detection. |
| s2:6e47dc89a4bd5b3836ee52401e5a76100575804e | An efficient approach to online bot detection based on a reinforcement learning technique | exclude: Likely server-log/network bot detection, not client-side anti-automation; no abstract | include: Evaluates RL-based client-side bot detection mechanism. |
| doi:10.1109/MLSD58227.2023.10303955 | Application of Advanced Systems of User Identification in APCS Control Subsystems | exclude: Fingerprinting for user identification in industrial control, not bot detection or anti-automation | include: Evaluates browser fingerprinting for user identification in web-based systems. |
| doi:10.1007/s00138-020-01160-8 | Development of a character CAPTCHA recognition system for the visually impaired community  | include: Evaluates deep-learning CAPTCHA solver, an automated attack on CAPTCHA | exclude: Focuses on accessibility for visually impaired, not anti-automation or bot detection. |
| doi:10.1016/J.PROCS.2021.04.036 | Cross-device User Tracking via Hybrid Model | exclude: Cross-device user tracking for advertising, not bot detection or anti-automation | include: Evaluates device fingerprinting for cross-device user tracking. |
| doi:10.1109/ICETET.2010.126 | Algorithm for Secured Online Authentication Using CAPTCHA | include: Evaluates CAPTCHA-solving attack (segmentation/recognition) achieving 88% accuracy | exclude: Pure proposal with no evaluation of attacks or mechanisms. |
| doi:10.1109/SEAMS.2012.6224398 | Model-based adaptive DoS attack mitigation | exclude: Server-side DoS mitigation architecture; CAPTCHA only incidental, not client-side anti-automation evaluation | include: Evaluates adaptive CAPTCHA presentation for web application DoS mitigation. |
| doi:10.1007/978-3-642-33448-1_7 | Economic Evaluation of Interactive Audio Media for Securing Internet Services | include: Economic evaluation of audio CAPTCHA-style challenges securing internet services | exclude: Title suggests general economic evaluation, not specific anti-automation mechanism research. |
| s2:9f21e5e305efd49a5011c11fa4bf9ff83214dbad | Breaking a Visual CAPTCHA | include: Evaluates automated attack breaking a visual CAPTCHA scheme | exclude: No abstract or venue; likely non-peer-reviewed or preprint. |
| doi:10.1109/SEAMS.2015.18 | Mitigating Browser Fingerprint Tracking: Multi-level Reconfiguration and Diversification | exclude: Anti-tracking privacy defense, not anti-automation or bot detection | include: Evaluates browser fingerprinting defense via reconfiguration. |
| doi:10.1007/b136509 | Human Interactive Proofs, Second International Workshop, HIP 2005, Bethlehem, PA, USA, May | include: HIP workshop proceedings cover CAPTCHA/interactive-proof anti-automation mechanisms | exclude: Proceedings volume lacks specific evaluation of mechanisms or attacks. |
| s2:af33e9cb9768bad01a2941ffb0549405276cf28a | 사용자 편의성과 효율성을 증진하기 위한 신뢰도 높은 이미지-텍스트 융합 CAPTCHA | include: CAPTCHA design paper; documents image-text fusion challenge mechanism | exclude: No evaluation or mechanism details provided; title only. |
| s2:b19c2aa855c247461d9caa48ea94b0b39d650001 | Framing Dependencies Introduced by Underground Commoditization | include: WEIS paper on underground market commoditization, covering economics of bypass services like CAPTCHA solving | exclude: Title suggests economics but lacks specific anti-automation mechanism evaluation. |
| s2:b1fdd1cb90330e0885ead385f49104c905e1ef69 | A Solver-Resistant Challenge Response Spam Protection System | include: Proposes solver-resistant CAPTCHA-style challenge mechanism for web spam protection | exclude: Title suggests spam protection, not client-side anti-automation mechanisms. |
| doi:10.4018/jwp.2012040105 | Script Familiarity and Its Effect on CAPTCHA Usability: An Experiment with Arab Participan | exclude: CAPTCHA usability study with humans; no mechanism evaluation, attack, or economics | include: Evaluates usability of client-side CAPTCHA mechanisms for bot detection. |
| s2:c047387be87f9c84c034d50c0608f31d2686e642 | Understanding the role of outsourced labor in web service abuse | include: Studies outsourced labor (e.g., CAPTCHA-solving farms) enabling web abuse bypass | exclude: No abstract; title suggests labor economics, not technical anti-automation mechanisms. |
| s2:ca69bc4ff6dcfbf4952083b84f3a503de389ccc1 | PhishDecloaker: Detecting CAPTCHA-cloaked Phishing Websites via Hybrid Vision-based Intera | exclude: Phishing detection; CAPTCHA cloaking evades scanners, not anti-automation | include: Evaluates VLM attacks against CAPTCHA-cloaked phishing detection. |
| doi:10.1109/WETICE.2007.176 | The GENIUS Grid Portal: Its Architecture, Improvements of Features, and New Implementation | exclude: Grid portal authentication description; no evaluation of anti-automation mechanism | include: Evaluates CAPTCHA implementation for preventing automated software in grid portal. |
| doi:10.1145/1953005.1953008 | DevilTyper: a game for CAPTCHA usability evaluation | exclude: CAPTCHA usability measurement via game; no anti-automation mechanism, attack, or economics evaluation | include: Evaluates CAPTCHA usability via behavioral input analysis. |
| doi:10.1007/978-3-642-41485-5_13 | Probabilistic Model Checking of CAPTCHA Admission Control for DoS Resistant Anti-SPIT Prot | exclude: VoIP anti-SPIT admission control, not web client-side anti-automation | include: Evaluates CAPTCHA-based anti-SPIT protection mechanisms. |
| doi:10.26634/jse.19.3.21701 | Price pulse-an intelligent multi-platform system for real time price tracking and forecast | exclude: Price-tracking application; CAPTCHA bypass incidental, not evaluated anti-automation attack research | include: Evaluates bypassing CAPTCHAs and JS defenses via headless automation. |
| doi:10.1007/978-3-319-75193-1_60 | Noisy Character Recognition Using Deep Convolutional Neural Networks | include: Deep CNN noisy character recognition, likely text-CAPTCHA solver evaluation | exclude: Focuses on OCR, not web anti-automation or LLM agent attacks. |
| doi:10.1109/ICPR48806.2021.9412914 | Cost-Effective Adversarial Attacks against Scene Text Recognition | exclude: Attacks scene text recognizers, not web CAPTCHA systems; no web anti-automation evaluation | include: Evaluates attacks on text-based CAPTCHA systems via adversarial examples. |
| doi:10.1109/FMLDS67896.2025.00135 | LIMA: Leveraging Large Language Models and MCP Servers for Initial Machine Access | exclude: LLM penetration testing on HackTheBox; not web client-side anti-automation | include: Evaluates LLM agents bypassing CAPTCHAs in penetration testing. |
| doi:10.61819/jnhfb.v14i3.18 | Securing Web-Based Surveys: A Three-Stage Strategy for Detecting and Preventing Fraudulent | exclude: Practical survey-fraud guide; no evaluation of anti-automation mechanisms | include: Evaluates device fingerprinting and CAPTCHA for bot detection. |
| doi:10.2196/60184 | From Doubt to Confidence—Overcoming Fraudulent Submissions by Bots and Other Takers of a W | exclude: Survey fraud case study; not evaluation of client-side anti-automation mechanisms or attacks | include: Evaluates bot evasion via cookies, VPNs, and CAPTCHA bypass in surveys. |
