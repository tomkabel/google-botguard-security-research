# Where Input Enters — Browser Automation, Delegation and Control of Attestation

---

**Author:** Abel, T. K.

**Keywords:** Client-side anti-automation, browser accessibility, delegated agents, Privacy Pass, attestation governance

---

## Abstract

A travel agent may have permission to find a train while lacking permission to buy a ticket. What could a website learn about that distinction from a click, a signature or an anonymous token? This selective review separates the interface that delivers input from the information an agent reads, the decision maker and the scope of a user's instruction. A change of controller can leave the delivery interface unchanged. We then compare who admits participants, who can refuse a request and what a user can contest. In the proposed MoLE architecture, one Moderator can decide which of many sources of evidence count for a service. Other services can choose independently. The European Digital Identity Wallet illustrates how public rules can constrain admission and preserve alternatives. These differences locate discretion in the designs. They do not measure market concentration or the effectiveness of deployed detectors.

---

## 1. Introduction

### 1.1 What a site can learn

A traveler asks an agent to find a train. The agent can read a departure board and select a fare. The traveler has authorized a search. Has the traveler also agreed to pay? A site might recognize the software that signed the request, verify a session key and observe an ordinary sequence of clicks. Each observation answers a different question. None specifies the terms of the traveler's instruction.

This distinction matters even when the observation is accurate. An accessibility interface can expose the name of the purchase button to software [1]. A vision-language model (VLM) can instead interpret a screenshot, as in WebVoyager [2]. Both descriptions concern how a system reads a page. Neither specifies the interface that delivers the selection. Treating a way of reading as a way of acting makes it difficult to interpret comparisons between agents.

### 1.2 Contributions

**C1. Classifying observations.** We separate the point of input delivery from observation, decision, browser integrity, platform and authority. The classification identifies what else must be known to interpret a signal. A signed request is an important boundary case. It can identify a signer even when the delivery channel is unknown. The classification makes no prediction about detection rates.

**C2. Comparing admission decisions.** We trace who can issue evidence, accept it and refuse renewal. A service can recognize many sources of evidence while reserving the choice of acceptable sources to one decision maker. Conversely, different services may choose independently, and public law can constrain refusal. We identify where discretion lies in each design. We lack the adoption and transaction data needed to estimate market concentration.

### 1.3 Scope and running cases

We consider desktop web interactions. In case A the traveler authorizes a timetable search by an agent. In case B an unrecognized automated client requests the same timetable. For B the existence of a mandate is unknown. The site may welcome both reads, require evidence of delegation for a reservation, or deny either request under a capacity rule. A separate payment instruction would change the scope of A.

Axis A records whether a site associates the request with an authenticated session. Axis B records the operation and the harm at issue. The earlier quadrants pair anonymous or authenticated access with resource use or account risk. A search before login falls in the anonymous resource quadrant and a search after login in its authenticated counterpart. Account recovery before login and payment after login illustrate the other two. The analyst records the service's concern separately from the client's intent.

Axis C records the point of input delivery. An application event, a browser automation command and a platform input event are distinct observations. A direct HTTP request has no browser input step. If a browser event is the earliest evidence, upstream delivery may be unknown. We reserve *Operator Synthesis* for software delivering input through the operating system. We record browser modifications independently, including an unknown integrity state. We make no inference about mobile browsers, embedded WebViews or native apps.

### 1.4 What would distinguish the cases?

A record of the user's instruction could establish a limited mandate. A verified signature over a request could support attribution to a key. An origin's policy determines whether either is sufficient for the particular operation. The distinction between these records organizes the historical review in Part I and the analysis of agents and credentials in Part II.

## 2. Background and related work

### 2.1 Challenges and their costs

A human puzzle asks for an answer that a verifier can check. The CAPTCHA literature documents both design changes [3] and the experience of people asked to solve challenges [4]. Motoyama and colleagues studied a market for answers in 2010 [5]. That historical finding gives a reason to separate the party submitting a response from the party doing the work. Its prices cannot value a contemporary task.

### 2.2 Observing the browser

Browser fingerprinting studies describe variation in observable software and device properties [6]. Picasso, for example, compared rendering results with device classes [7]. A class match is compatible with many users and controllers. A behavioral classifier asks a different question. BeCAPTCHA-Mouse evaluates separation of particular sets of trajectories [8]. Generalizing that result requires a target population and a sampling process.

### 2.3 Reusing evidence

Privacy Pass introduced a way to reuse evidence of an earlier successful check without carrying a stable user identifier in each token [9]. Its architecture allows different attestation procedures [10]. Web Authentication (WebAuthn) instead associates a public key credential with a relying party [11]. Repeated recognition of that credential serves the relying party's purpose. The privacy properties of one design cannot be inferred from the use of cryptography in both.

### 2.4 Who bears the burden?

Security costs can fall on a different party from the one choosing a control [12]. A service may see fewer requests at its support desk while users spend longer recovering access. A user who leaves before contacting support is particularly hard to count. We therefore separate service costs, user outcomes and client resource use.

### 2.5 Closest comparisons

The fingerprinting survey [6] organizes attributes and their applications. The CAPTCHA survey [3] organizes challenges and responses. Both inform the observation column of Table 3.1. Bonneau and colleagues [13] compare authentication schemes across security, usability and deployability, including dependence on trusted parties. Their comparison already makes institutional dependence relevant to security. RFC 9576 [10] goes further in describing how combining roles affects privacy.

Our narrower comparison follows a decision through those roles. For the traveler's agent and the unrecognized client, which party could accept the same evidence for a read and refuse it for a purchase? Who could reverse that refusal? We use the same questions for an anonymous token and a public wallet, even though their purposes differ. We do not claim priority for a taxonomy of browser attributes or for the observation that intermediaries exercise discretion.

## 3. PART I: A historical classification of client evidence

### 3.1 Selection and evidence limits

This is a selective review. The initial discovery pass has no surviving query log or reliable date range. The recoverable search window is 23 September 2026 for retrieval and 23–24 September for model screening and coding. We treat that exercise as a pilot. We selected the documents discussed here for their relevance to a mechanism or governance decision and identify them at the point of use.

**Search record.** The pilot combined bot detection, mitigation, fingerprinting or CAPTCHA terms with terms for architecture, costs, attestation and agents. The original account reports 74 arXiv and 443 Semantic Scholar hits. Only the merged records survive. Matching the first 40 normalized title characters could merge different works or retain versions of the same study. We cannot reconstruct the duplicate pairs.

**Screening record.** Of 444 records, 334 had cached abstracts and 110 had titles alone. Two models agreed on 398 decisions before adjudication (Cohen's κ = 0.79). Model adjudication of 46 differences left 195 includes and 249 exclusions. The coding pass had 14 disputes (κ = 0.76). Agreement measures consistency between the models. There is no independent human reference set for estimating accuracy.

The pilot assigned 162 records to CAPTCHA, 3 to Type I, 8 to II, 8 to III, 3 to IV, 2 to V, 7 to economics and 2 to other work. Only 24 received a Type I–V label. These are counts of retrieved records. They cannot establish deployment prevalence, coverage of a mechanism or exhaustion of possible classes. We carry no pilot decision forward as a finding. Independent screening and full-text extraction remain open.

### 3.2 Mechanisms and inference limits

Table 3.1 asks the same substitution question for each mechanism. If another decision maker used the same interface, which evidence would still need to be explained? The limiting examples are logical possibilities. A site may have additional evidence.

| Mechanism | Observation and source | What a change of decision maker leaves unresolved |
|---|---|---|
| I. Execution | A rendering response fits a device class [7] (abstract). | The same environment can serve another controller. |
| II. State | Repeated attributes support a proposed link across visits [6] (survey of tracking). | A continuing profile can have a new operator. The site's scoring rule is unknown. |
| III. Behavior | A trajectory matches a learned class [8] (evaluation). | Other controllers may generate overlapping observations. Error rates depend on the comparison population. |
| IV. Anonymous token | A token verifies under an accepted issuer key [10] (sec. 3). | A new decision may follow issuance. The original check determines what the token means. |
| V. Key binding | A credential signs a fresh challenge [11] (sec. 7.2). | An authorized key can serve a different workflow. The signed contents delimit the inference. |
| Human puzzle | A response satisfies a challenge [3] (survey). | The responder may differ from the requester [5]. |
| Computation | A work proof meets a difficulty condition [14] (client puzzles). | The verifier learns that work was supplied. Who chose the operation remains open. |

Table: Table 3.1. What client evidence can establish when the controller changes.

For both the traveler's agent and the unrecognized client, the same browser could yield the same rendering class. Session continuity would add evidence about the profile. A signed mandate restricted to reading timetables would add evidence about the operation. Neither observation follows from the rendering result.

The work puzzle in RFC 8019 [14] is a protocol analogy from network security. Its use here defines the category without claiming desktop deployment. Human puzzles and computational work can in principle precede any of the four operations in §1.3. Labor on a puzzle is distinct from a Type III measurement of movements during the puzzle.

### 3.3 Multiple mechanisms in one interaction

Consider the early Privacy Pass example of a solved challenge followed by token issuance [9]. The challenge and Type IV describe different steps. A service that also retains a session identifier adds a state dependency. A service could remove the puzzle while keeping the token interface. The change would alter the meaning of eligibility even if the redemption transcript had the same format.

We record dependencies on state, orchestration, devices and accounts separately. A device can hold account credentials, an application can coordinate several steps and a site can retain state across them. Their coexistence gives no ordering of strength. Unobserved mechanisms remain unknown, and an observation with no suitable code can require a new category.

### 3.4 Evidence audit

A historical account of one deployment cannot establish a general model of a browser's internal checks. We withdrew claims about proprietary execution, rotation, event collection and timing where the sources did not independently establish the same behavior in the same version. Evidence that an event was collected would still leave its weight in a decision unknown. A null effect under one configuration cannot settle that question elsewhere.

The distinction affects the scope of Table 3.1. Type I requires evidence for the observed computation only. Type II describes the possibility of linking visits. We have no general estimate of profile lifetime. Removing the pilot labels and the disputed implementation accounts leaves the cited examples and the governance comparison intact. It also leaves us unable to rank deployed products by effectiveness.

## 4. PART II: Agents, observation and input delivery

### 4.1 Changing one dimension at a time

Consider an unmodified desktop browser showing the timetable. In the first pair, a fixed rule and a language model each receive the same list of accessible names and choose the same train. Both deliver the choice through the same platform input interface. The decision maker changes. Axis C stays fixed.

In the second pair, keep the rule, list and selected train fixed. Deliver the selection once through a browser command and once through the platform. Axis C changes. Any difference in recorded events could now be investigated as a delivery effect, provided the platform, browser and instrumentation also remained fixed. These are classification examples. They supply no measured effect.

### 4.2 Reading and acting

The W3C accessibility mappings describe how user agents expose roles and states through platform APIs, including UI Automation and AT-SPI [1] (secs. 1.1–1.2 and 3.4). A semantic observation can therefore originate outside the browser process. Actual coverage depends on the platform, browser and page. A diagram without an accessible description and a button with a meaningful name pose different observation problems.

Visual input may help interpret the diagram. A semantic name may resolve two visually identical icons. A reader using assistive technology may also combine the two. The observation channel alone cannot distinguish assistance, delegation and autonomous software. Nor does an operating system event, without a trusted record of its origin, identify a physical device or a person.

### 4.3 Combining client and server evidence

Browser integrity is an assumption about the producer of a report. A modified browser changes confidence in the report even if the delivery interface stays fixed. Conversely, an intact browser can report accurately while lacking information about the party directing it.

The server can compare transport and browser properties, consult reputation or apply a rate limit over a defined scope. A consistency check concerns agreement between observations. A quota decision concerns activity in a window. Even perfect agreement would leave room for a quota refusal. Likewise, an inconsistency might reflect an intermediary. Interpreting such decisions requires the actual policy and measured error rates. Appendix F considers continuity across requests.

### 4.4 What a comparison would need

An estimate of a delivery effect needs the same tasks and decision process across channels. An estimate of a controller effect needs the converse. Evaluation of a decision policy also requires a definition of permitted use, including delegated access, and outcomes for legitimate users. Task completion, classification and authorization are separate endpoints. A change in one need not imply a change in either of the others.

## 5. Accounting for costs and user outcomes

### 5.1 Common period and units

Fix an observation period, service, task, geography and currency before comparing policies. Use euros valued at 16 December 2026. For a dated foreign quote the conversion convention is native currency units per euro from the European Central Bank reference series [15]. No conversion enters the results. A missing observation or an incomparable service unit leaves the amount unknown.

Table 5.1 specifies the denominators. Count all attempts started in the period and follow them to a common cutoff. Group retries by task, count a completed task once and report unresolved outcomes separately. Attribute costs to the same cohort, including the cost of unsuccessful attempts.

| Quantity | Numerator | Denominator |
|---|---|---|
| Client cost per attempt | Allocated client cost | All attempts |
| Client cost per completion | Same cost, including failures | Distinct completed tasks |
| Service cost per request | Service, review and support costs | All requests |
| Challenge incidence | Legitimate tasks challenged at least once | Legitimate tasks |
| False rejection | Legitimate tasks finally refused | Adjudicated legitimate tasks |
| Abandonment | Legitimate tasks left unfinished by the user | Legitimate tasks followed to outcome |

Table: Table 5.1. Cohort measures for one service and observation period.

An empty or unknown denominator gives an undefined rate. Zero observed spend has a different meaning from missing prices. If legitimacy is adjudicated only after a complaint, the observed rejection rate describes that selected population. A user who disappears could have completed the task elsewhere. The effect on conversion remains unknown.

### 5.2 Development, maintenance and use

Let F be the share of initial authoring allocated to this cohort, M its maintenance cost and U the sum of recurring costs. The cost per completion is (F + M + U) divided by distinct completions. A second design has a lower cost per completion only when its full numerator times the first design's completions is smaller than the converse product, with both completion counts positive. Equal attempt costs alone cannot decide this comparison.

An offline model call used to repair a workflow belongs in M. A call made during a request belongs in U. Changed lines do not measure staff time, recurrence or reliability. For each billed call, separate uncached input, eligible cache writes, cache reads and output according to the provider's tariff. Apply a rate to each disjoint billed quantity in its own units. With caching disabled the read and write quantities vanish. Eligibility, expiry and realized reuse are unknown without billing records.

A browser consumes processor time, memory and rendering capacity over a duration. Converting those demands to cost requires utilization and an allocation rule for idle capacity. A bundled instance charge already covering rendering cannot also be charged as a separate rendering service. We lack comparable labor, network, compute and device observations. The accounting identity supplies no empirical ordering between scripts and agents.

### 5.3 Capacity and retirement

For a device retired early, allocate acquisition less realized residual value across actual service through retirement. Add only operating expenses outside that amount. Divide by observed usable redemptions for the same allocation if available. Issuance, attempted redemption and acceptance have different units. An expired or revoked credential may produce no accepted requests.

A hypothetical allowance of one token per day leaves the subject of the limit unspecified. A device, account or origin could each define a different population. Even a documented limit would give a ceiling rather than realized utilization. Summing nominal limits across sites assumes independent capacity. Assuming one shared pool also needs evidence. We infer no universal token price.

### 5.4 Service and user accounts

The operator account includes service delivery, manual review, support and residual loss after the policy. Count the margin lost on a transaction once even if both a refusal and a support ticket are recorded. The cost of staff time on that ticket is a separate resource. Keep a user's time, repeated challenges, inaccessible tasks and loss of delegated access in a separate account. An alternative channel can shift effort to the user or a helper.

For the timetable service, refusing an agent may move a user to a staffed telephone line. Measuring only completed web purchases would omit the support cost and the time spent waiting. Without matched outcomes across channels, the direction of the net effect is unknown.

## 6. Who controls admission?

### 6.1 A signature and its limits

In case A, suppose the agent signs both a timetable request and a purchase request using the same key. The site validates each signature over the covered HTTP components [16]. The Web Bot Auth working group draft [17] (secs. 4–7) associates a signing identity with a key through discovery and verification. Subject to key control and freshness checks, the site can attribute the covered requests to the signer. The traveler's permission to search supplies no evidence of consent to purchase.

A provider's assertion about initiation is another possible input. The separate initiation proposal explicitly leaves scoped delegation outside its scope [18]. The site could require independent evidence binding the traveler, agent, operation and terms before accepting payment. Conversely, case B may lack a recognized signer while requesting a public timetable the site makes available to anyone. Successful identification is neither a universal prerequisite for access nor sufficient authority to spend.

### 6.2 Following a refusal

Table 6.1 separates the party choosing acceptable evidence from the party holding it. We use recourse narrowly. A retry or a fresh credential can restore access without giving the user any way to contest the original decision. Where a protocol defines no appeal, a separate service procedure or legal remedy may still exist.

| Design and locator | Admission and refusal | What can be linked | Recourse in scope |
|---|---|---|---|
| Web Bot Auth draft [17] (secs. 4–7) | The signer publishes keys. The origin chooses trusted identities and can reject a valid signature. | Reuse of the same signing identity is visible to an origin. Comparing identifiers requires no secret. | The operator can correct key publication. Access disputes remain with the origin. |
| WebAuthn [11] (secs. 6–7) | The relying party registers credentials and verifies assertions. It can decline registration or access. | A relying party recognizes its credential. Account data may link sessions even without cooperation across sites. | The account holder depends on the relying party's recovery policy. |
| Privacy Pass [10] (secs. 3–4) [19] (secs. 5–6) | The origin chooses issuers. The issuer conditions issuance on attestation. Either decision can block use. | Blind issuance separates token transcripts. Combined roles can join network or timing information. | A client can seek an accepted alternative if offered. The protocols specify no appeal. |
| MoLE draft [20] (secs. 5, 7–9, 11) | A service uses a Moderator. It accepts a set of Anchors and can withhold an update. | The design hides the chosen Anchor within its set even under collusion. Timing and small sets may identify a client. | A client can try another accepted Anchor if eligible. No common appeal is defined. |
| EU wallet framework [21–23] (Arts. 5a–5b and ch. 6) | Public rules govern providers and registration. The relying party requests attributes and the user may decline. | Revealing the same identifying attribute can join transactions even without provider collusion. | Users can report suspect requests and use alternatives under Article 5a. A dispute over a particular service remains separate. |

Table: Table 6.1. Admission, linkability and recourse under each design's stated assumptions.

**Privacy Pass roles.** The Attester evaluates the client under a deployment policy. The Issuer issues tokens. The Origin decides whether to accept a token. RFC 9576 [10] (secs. 3.5–3.6 and 4) considers which roles share information. RFC 9578 [19] (secs. 5–6) specifies privately and publicly verifiable issuance. In the first case verification depends on a secret. In the second, possession of the public verification key suffices to check a token. Neither construction mandates a device check or chooses the origin's trusted issuers.

Separating issuance and redemption does not hide a login cookie sent at redemption. If an attester sees a client address and an origin sees the same address moments later, sharing those observations can narrow the anonymity set. It matters whether two roles have distinct operators, whether traffic is relayed and whether the context admits many eligible clients. A list of issuer keys by itself measures none of these conditions.

### 6.3 From endorsement to a new credential

Mozilla's PACT description [24] proposes one Moderator nominated by a site. The MoLE architecture allows different deployment arrangements, including a site acting as Moderator [20] (sec. 9.4). An Anchor can recognize an existing relationship such as an account. It grants an Endorsement. A Moderator specifies acceptable Anchors. The client redeems evidence of an acceptable endorsement to obtain a credential from that Moderator. The design aims to hide the client's particular Anchor within the acceptable set [20] (secs. 4–7).

When challenged, the client presents a credential to its issuing Moderator. The Moderator learns whether the predicate is satisfied and can provide an update. An accepted operation and continued eligibility are different outcomes. In particular, refusing a replacement can end use of a spent credential without reversing the accepted operation. Another eligible endorsement might still support new issuance.

**Credit and rate limits.** The companion protocols draft [25] (sec. 5.2) gives an Anonymous Credit Token (ACT) construction. The Moderator sets the initial balance. A client proves that its hidden balance covers a public spend. The Moderator chooses a return amount bounded by the spend plus the offered top-up. With a valid refund the new balance equals the old balance less the spend plus the return. A smaller return reduces credit, an equal return preserves it and a larger return increases it. The client cannot award itself credit. Without a refund the spent credential has no usable successor in that exchange.

The presentation reveals public amounts, the predicate result and a single-use nullifier for detecting reuse. Privacy depends on what these choices disclose [25] (secs. 5.2 and 7.1). By comparison, the expired Anonymous Rate-Limited Credential (ARC) proposal [26] (introduction) bounds repeated presentations within a context. A context limit does not encode the same history of rewards and deductions. The choice of credential protocol matters even within MoLE, which also describes a reverse flow using Privacy Pass [25] (sec. 5.3).

**Feedback about Anchors.** The July architecture draft [27] (sec. 8) marked a discussion of aggregation for future work. The November revision [20] (sec. 8), the latest listed at our December review, explicitly says Moderators need feedback and leaves the information and mechanism undefined. It names per-Anchor abuse rates as an open design question. Mozilla [24] describes encrypted shares and private aggregation such as Prio to inform trust decisions. The proposed recipient learns an aggregate about an Anchor. The architecture leaves the aggregation parties, release rules and exact statistic unsettled. It requires no particular multiparty computation. An update of one client's credit can take place without that aggregate.

### 6.4 Diversity, concentration and the public alternative

Consider two services accepting the same large set of Anchors. If both rely on one Moderator with one policy, that Moderator could exclude a source for both. With independent Moderators one refusal might apply only to the first service. The Anchor count is identical. The scope of a refusal changes. Conversely, several nominally separate Moderators might adopt identical lists under common control. Testing concentration requires evidence of ownership, actual policy choices, traffic shares and switching costs.

An overgenerous Anchor can affect decisions wherever it is accepted. Its effect depends on eligibility, renewal, the Moderator's policy and the site's own controls. An Anchor excluded by one policy need have no effect there. Feedback might help distinguish sources at the cost of releasing additional information. A Moderator that varies the accepted set for a single client could itself undermine anonymity [20] (secs. 8–9 and 11).

The European Digital Identity (EUDI) Wallet provides a different institutional example. Our legal reading is provisional pending direct verification of the enacted and implementing texts. Regulation (EU) 2024/1183 amends eIDAS [138, Arts. 5a, 5b and 5f]. It provides for wallets supplied or recognized by Member States, registration of relying parties and acceptance obligations for specified services under defined conditions. Voluntary use and continued access by other means constrain exclusion. These obligations have scope and implementation dates. They do not establish availability in every country on the review date.

The implementing rules on protocols and interfaces [22] and the wallet architecture [23] (chs. 5–6) distinguish wallet providers, issuers of identification data and attestations, and relying parties. Registration can constrain which attributes a service declares it needs. A user may approve disclosure of selected attributes. Revealing a name can still enable linkage. Selective disclosure alone establishes neither use of a zero-knowledge proof nor uniqueness of a person across accounts. We have no inventory of deployed proof systems.

After device loss, restoring a wallet and obtaining fresh attestations depend on the provider and issuer lifecycles [23] (secs. 6.3–6.6). Alternative access can matter during that interval. A user may report a suspicious request through the wallet under Article 5a(4). Such reporting does not itself overturn a refusal. Public governance supplies a counterexample to an exclusively private admission model. It can also concentrate decisions in registries or certification bodies. It is a comparison of authority, without implying that identity presentation and anonymous abuse prevention are interchangeable.

## 7. Open questions

### 7.1 Which observations change a decision?

A site could observe a controller change without changing its decision. Conversely, an unchanged request could encounter a new quota. A useful evaluation would record the policy version, the evidence available at decision time and the reasons for any refusal. It would distinguish users relying on assistive technology from users delegating an operation and allow overlap between those groups.

### 7.2 How far does one refusal reach?

An informative measure would follow an excluded source across services, identify who could restore access and record the time and burden of doing so. The strongest challenge to concentration is a working alternative with independent admission and low switching cost. A nominally available alternative that requires the same unavailable credential provides little information about recovery.

### 7.3 What evidence is missing?

Independent screening could identify mechanisms absent from this classification. Full-text study families could separate replications from reports about the same system. A deployment study could then ask how often formal role separation corresponds to independent operators. The present document comparison cannot answer those questions.

## 8. Conclusion

A click on a fare can be consistent with a rule, an agent or a person choosing it. Recording where the click entered the browser narrows the interpretation of a signal while leaving the authority to purchase unresolved. A request signature adds evidence about the signer. The scope of the user's instruction still needs its own evidence.

The same distinction applies to institutions. A client may choose among several acceptable Anchors while one Moderator determines the entire set. Independent Moderators or public obligations can limit the reach of that decision. The critical question for a refused user is which other party, if any, can restore access.

## References

**[1]** W3C. "Core Accessibility API Mappings 1.2." Candidate Recommendation Draft, 3 December 2026. https://www.w3.org/TR/2026/CRD-core-aam-1.2-20261203/

**[2]** H. He, W. Yao, K. Ma, W. Yu, Y. Dai, H. Zhang, D. Cai, and D. S. Weld. "WebVoyager: Building an End-to-End Web Agent with Multimodal Models." In *Proc. Annual Meeting of the Association for Computational Linguistics (ACL)*, 2024.

**[3]** M. Guerar, L. Verderame, M. Migliardi, F. Palmieri, and A. Merlo. "Gotta CAPTCHA 'Em All: A Survey of 20 Years of the Human-or-Computer Dilemma." *ACM Comput. Surv.*, Vol. 54, No. 9, Article 192, pp. 1–33, 2021. DOI: 10.1145/3477142.

**[4]** A. Searles, Y. Nakatsuka, E. Ozturk, A. Paverd, G. Tsudik, and A. Enkoji. "An Empirical Study & Evaluation of Modern CAPTCHAs." In *Proc. USENIX Security Symposium*, pp. 3081–3097, 2023. URL: https://www.usenix.org/conference/usenixsecurity23/presentation/searles.

**[5]** M. Motoyama, K. Levchenko, C. Kanich, D. McCoy, G. M. Voelker, and S. Savage. "Re: CAPTCHAs—Understanding CAPTCHA-Solving Services in an Economic Context." In *Proc. USENIX Security Symposium*, 2010.

**[6]** P. Laperdrix, N. Bielova, B. Baudry, and G. Avoine. "Browser Fingerprinting: A Survey." *ACM Trans. Web*, Vol. 14, No. 2, Article 8, pp. 1–33, 2020. DOI: 10.1145/3386040.

**[7]** E. Bursztein, A. Malyshev, T. Pietraszek, and K. Thomas. "Picasso: Lightweight Device Class Fingerprinting for Web Clients." In *Proc. 6th Workshop on Security and Privacy in Smartphones and Mobile Devices (SPSM '16)*, pp. 93–102. ACM, 2016. DOI: 10.1145/2994459.2994467.

**[8]** A. Acien, A. Morales, J. Fierrez, and R. Vera-Rodriguez. "BeCAPTCHA-Mouse: Synthetic Mouse Trajectories and Improved Bot Detection." *Pattern Recognition*, Vol. 127, 108643, 2022. DOI: 10.1016/j.patcog.2022.108643.

**[9]** A. Davidson, I. Goldberg, N. Sullivan, G. Tankersley, and F. Valsorda. "Privacy Pass: Bypassing Internet Challenges Anonymously." *Proc. on Privacy Enhancing Technologies (PoPETs)*, Vol. 2018, No. 3, pp. 164–180, 2018. DOI: 10.1515/popets-2018-0026.

**[10]** A. Davidson, J. Iyengar, and C. A. Wood. "The Privacy Pass Architecture." *RFC 9576*, IETF, June 2024. DOI: 10.17487/RFC9576.

**[11]** J. Hodges, J.C. Jones, M.B. Jones, A. Kumar, and E. Lundberg, Eds. "Web Authentication: An API for Accessing Public Key Credentials, Level 2." *W3C Recommendation*, 8 April 2021. URL: https://www.w3.org/TR/2021/REC-webauthn-2-20210408/.

**[12]** R. Anderson and T. Moore. "The Economics of Information Security." *Science*, Vol. 314, No. 5799, pp. 610–613, 2006. DOI: 10.1126/science.1130992.

**[13]** J. Bonneau, C. Herley, P. C. van Oorschot, and F. Stajano. "The Quest to Replace Passwords: A Framework for Comparative Evaluation of Web Authentication Schemes." In *Proc. IEEE Symposium on Security and Privacy (S&P)*, pp. 553–567, 2012. DOI: 10.1109/SP.2012.44.

**[14]** Y. Nir and V. Smyslov. "Protecting Internet Key Exchange Protocol Version 2 (IKEv2) Implementations from Distributed Denial-of-Service Attacks." RFC 8019, 2016. DOI: 10.17487/RFC8019.

**[15]** European Central Bank. "Euro foreign exchange reference rates." EXR, daily reference series, units of currency per euro. https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html

**[16]** A. Backman, J. Richer, and M. Sporny. "HTTP Message Signatures." *RFC 9421*, IETF, February 2024. DOI: 10.17487/RFC9421.

**[17]** IETF Web Bot Auth Working Group. "HTTP Message Signatures for automated traffic." Internet-Draft draft-ietf-webbotauth-httpsig-protocol-01, 29 October 2026. https://datatracker.ietf.org/doc/html/draft-ietf-webbotauth-httpsig-protocol-01

**[18]** "Provider Initiation Assertions for Web Bot Auth." Individual Internet-Draft draft-kunstmann-webbotauth-initiation-assertion-00, 6 December 2026. https://datatracker.ietf.org/doc/html/draft-kunstmann-webbotauth-initiation-assertion-00

**[19]** S. Celi, A. Davidson, S. Valdez, and C. A. Wood. "Privacy Pass Issuance Protocols." *RFC 9578*, IETF, June 2024. DOI: 10.17487/RFC9578.

**[20]** S. Schlesinger et al. "Moderation of unLinkable Endorsements (MOLE) Architecture." Internet-Draft draft-jms-mole-architecture-01, 2 November 2026. https://datatracker.ietf.org/doc/html/draft-jms-mole-architecture-01

**[21]** Regulation (EU) 2024/1183 amending Regulation (EU) No 910/2014 as regards establishing the European Digital Identity Framework. OJ L, 30 April 2024. CELEX 32024R1183.

**[22]** Commission Implementing Regulation (EU) 2024/2982 of 28 November 2024 on protocols and interfaces to be supported by the European Digital Identity Framework. CELEX 32024R2982.

**[23]** European Digital Identity Wallet. "Architecture and Reference Framework." Version 2.7.3, chapters 5 and 6. https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/releases/tag/v2.7.3

**[24]** D. Jackson. "PACT: Anonymous Credentials for the Web." *Mozilla Hacks*, June 23, 2026. URL: https://hacks.mozilla.org/2026/06/pact-anonymous-credentials-for-the-web/. Accessed September 24, 2026.

**[25]** S. Schlesinger et al. "MOLE Protocols." Internet-Draft draft-jms-mole-protocols-01, 2 November 2026. https://datatracker.ietf.org/doc/html/draft-jms-mole-protocols-01

**[26]** C. Yun and C. A. Wood. "Privacy Pass Issuance Protocol for Anonymous Rate-Limited Credentials." Internet-Draft draft-yun-privacypass-arc-02, 20 October 2025. https://www.ietf.org/archive/id/draft-yun-privacypass-arc-02.html

**[27]** S. Schlesinger et al. "Moderation of unLinkable Endorsements (MoLE) Architecture." Internet-Draft draft-jms-mole-architecture-00, 6 July 2026. https://datatracker.ietf.org/doc/html/draft-jms-mole-architecture-00

**[28]** Á. Fülöp, L. Kovács, T. Kurics, and E. Windhager-Pokol. "Balabit Mouse Dynamics Challenge Data Set." 2016. URL: https://github.com/balabit/Mouse-Dynamics-Challenge.

**[29]** Melious. "Model hub" (per-model pages for glm-5.3-flash, qwen3.8-27b, kimi-k2.7-code, kimi-k3, and mistral-small-4-119b-instruct with EUR list prices per million tokens). Accessed September 23, 2026. URL: https://melious.ai/hub/models.

**[30]** Directive 2002/58/EC of the European Parliament and of the Council of 12 July 2002 (Directive on privacy and electronic communications), Art. 5(3), as amended by Directive 2009/136/EC. OJ L 201, 31.7.2002, p. 37.

**[31]** Regulation (EU) 2016/679 (General Data Protection Regulation), Art. 6(1)(f) and Recital 49. OJ L 119, 4.5.2016, p. 1.

**[32]** Regulation (EU) 2022/1925 (Digital Markets Act), Art. 6(7). OJ L 265, 12.10.2022, p. 1.

**[33]** M. Thomson, Ed., and C. Benfield, Ed. "HTTP/2." *RFC 9113*, IETF, June 2022. DOI: 10.17487/RFC9113.

**[34]** J. Iyengar, Ed., and M. Thomson, Ed. "QUIC: A UDP-Based Multiplexed and Secure Transport." *RFC 9000*, IETF, May 2021. DOI: 10.17487/RFC9000.

**[35]** M. Husák, M. Čermák, T. Jirsík, and P. Čeleda. "HTTPS Traffic Analysis and Client Identification Using Passive SSL/TLS Fingerprinting." *EURASIP Journal on Information Security*, Vol. 2016, Article 6, 2016. DOI: 10.1186/s13635-016-0030-7.

**[36]** P. A. Grassi, J. L. Fenton, et al. "Digital Identity Guidelines: Authentication and Lifecycle Management." *NIST Special Publication 800-63B*, June 2017 (with subsequent updates). URL: https://doi.org/10.6028/NIST.SP.800-63b

**[37]** T. K. Abel. "What Client-Side Trust Is Actually Worth." *tomabel.ee*, 2026. URL: https://tomabel.ee/disclosures/what-client-side-trust-is-actually-worth. Self-citation, not peer-reviewed.

**[38]** T. K. Abel. "The Achilles' Heel of Estonia's e-State — Smart-ID / eID Research." *tomabel.ee*, 2026. URL: https://tomabel.ee/disclosures/smart-id-achilles-heel. Self-citation, not peer-reviewed.

---

## Appendix A: Ethics considerations

The review uses public documents. The historical pilot used local forms, vendor test keys and a commercial model service. The service received task inputs and public titles and abstracts. The authors report no live attacks against production services, no reverse engineering for the paper and no recruitment of human participants. The historical analysis reused public Balabit mouse traces [28]. The traces are outside the distributed artifact. We do not infer consent for other uses or a formal ethics determination from public availability.

## Appendix B: Open science

The public artifact *Where Input Enters — Review records and historical measurements* is maintained at https://github.com/tomkabel/google-botguard-security-research. The frozen predecessor is available at https://github.com/tomkabel/google-botguard-security-research/tree/7941f9f15c1113dc464e55ffac4700d23e65ccbf. The working revision includes the review protocol, merged records, adjudication files, accounting checks and a separate historical archive. The original search exports are missing. The abstract and model response caches are local. This named edition is distinct from any future anonymous submission.

## Appendix C: Use of AI tools

The historical form pilot used hosted models through Melious [29]. The provider identifiers, including glm-5.3-flash, qwen3.8-27b and kimi-k3, label the archived runs. The local analysis records usage estimates. We cannot independently establish provider hardware, exact model weights or billed spend.

Two models, glm-5.3-flash and mistral-small-4, screened and coded the September records. Claude adjudicated disagreements. Claude also assisted with the previous manuscript, implementation, source checks and mock reviews. Codex assisted with this revision, evidence retrieval, drafting and build checks. Human verification of this revision and independent human screening remain outstanding.

## Appendix D: EU legal scope

Application depends on jurisdiction, actors and processing. Under national implementations of the ePrivacy Directive [30], Article 5(3) addresses storage of or access to information on terminal equipment. Exceptions include transmission and strict necessity for a service explicitly requested by the user. A general security purpose alone does not determine necessity.

Where processing of personal data falls within the GDPR [31], it requires a lawful basis. Article 6(1)(f) requires necessity and a balance of interests where available. Recital 49 addresses network security. Neither resolves the separate terminal access question. Article 6(7) of the Digital Markets Act [32] concerns designated gatekeepers and covered interoperability obligations, subject to integrity protections. Application to a particular attestation interface needs a decision about scope. We infer no general right to issuer admission.

## Appendix E: Coding uncertain cases

For the first pair in §4.1 record semantic observation, the respective rule or model, platform delivery, the stipulated unmodified desktop browser and the mandate if supplied. For the second pair change delivery alone. When the evidence consists only of a site log, leave unobserved fields unknown. A browser modification changes the integrity field. A change of user consent changes the authorization field. Neither requires recoding the input path.

## Appendix F: Server-side traffic continuity

A service can ask whether successive requests in a session are consistent with the same network client. HTTP/2 settings [33], QUIC transport parameters [34] and observations of TLS handshakes [35] supply examples. These sources were selected separately from the September search. A change in the decision maker can leave these properties unchanged. A change of network, software version or intermediary may alter them for the same person.

A continuity score provides evidence about a sequence of connections. It supplies no authentication of a person [36] or record of the user's mandate. A service that terminates its own connections can evaluate continuity without an external issuer. This limits the scope of the concentration argument in §6. A service relying on a common intermediary may instead depend on that intermediary's data and policy.

The accounting in §5 applies at the session level. Evaluation costs accrue across sessions, while the proportion of legitimate sessions escalated and the cost of review require separate observations. We lack matched measurements for these quantities.

**Disclosure.** The author has implemented continuity scoring at the network edge and discussed context binding in two essays [37, 38]. The implementation and essays motivate this example. They provide no independent estimate of accuracy.
