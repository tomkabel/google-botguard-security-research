# Google BotGuard and the 2021 sign-in claim

In 2021 Tom Kristian Abel harvested a BotGuard token from a stealthed
headless browser (go-rod + go-rod/stealth) and injected it into the
`bgRequest` parameter of a MITM phishing proxy, which let the proxied
sign-in proceed to full login. BotGuard is the check that blocks such
proxies at Google's `accountLookup` step, so reaching password entry and
beyond means the ported, cross-context token was accepted there. **This
is the author's own firsthand result, not independently reproduced**, and
the exploit code was deliberately withheld from this repository.

This review states what that result does and does not establish, and
summarizes two independent sources on reCAPTCHA and YouTube. No live
service was tested for this review.

The 2021 commit dates the account. The corroboration is the author's
own: the write-up and the `botguard.png` "working exploit" screenshot
show the method running end to end.

The general technique predates the account. PyPI [records the release of
`captcha-harvester` 1.0.1][prior] on 24 April 2020. It let one process
collect CAPTCHA tokens for use by another. This review claims no novelty
for that idea and draws no conclusions about Google sign-in from that tool.

### What the result establishes, and what it does not

- **The ported token was accepted.** BotGuard guards the `accountLookup`
  request that a MITM proxy must make on the victim's behalf; without a
  valid `bgRequest` token that request is blocked, throttled or
  challenged. The sign-in proceeded to full login, so the token minted in
  a separate stealthed browser passed that check in the proxy's context.
  This is the architectural weakness the research names: the token proves
  that *a* browser did the work, not that *this* session did, so it ports.
- **What is not pinned down.** The repository keeps no dated request and
  response traces, BotGuard build identifiers or matched control runs, so
  it supports no measurement of how much the harvested token raised the
  odds of the captured session surviving — not being invalidated
  afterwards — or of how much faster it reached one. The result is a
  single author-reported success, not a quantified study.

## What the other sources establish

### reCAPTCHA

[Cypa (@dsekz) in *botguard-reverse*][cypa] interprets one reCAPTCHA
sample as checking whether a request came from a browser. That interpretation
leaves open which fingerprinting signals the service collects. Cypa
[limits the published script to the supplied bytecode][sample]. Opcode
numbers, register indices and variable names can change across builds.

- **Interpreter.** Cypa identified the instructions of a JavaScript virtual
  machine (VM) with numbered registers. [Loading instruction handlers at
  runtime][handlers] changes the available operations without necessarily
  rewriting the bytecode. A property-existence instruction alone does not
  identify the property being tested.
- **Timing.** Cypa [traces how elapsed time can change a seed][timing]
  used by the [bytecode reader][reader]. That can change subsequent reads.
  The source reports no measurement of server rejection.
- **Inspection.** Cypa describes [an `Object.create`-style call][getters],
  shown as `f.create`, with getters in the property descriptors. Reading an
  affected property can pop an item from `t.prototype[vp]`, a stack shared
  with the bytecode reader. Cypa also reports successfully logging instruction
  execution. The side effect depends on what gets accessed.

Google's [public reCAPTCHA verification rules][verify] apply to a different
object, the user response token. It expires after two minutes and can be
verified once. The web verification result includes the hostname. These
rules tell us how often that response can be verified. They establish no
such limits for Google sign-in.

### YouTube web player

[LuanRT's BgUtils][bg] distinguishes a server-issued integrity token from
the player's Proof of Origin (PO) tokens. Its [web player notes][types]
describe a cold-start placeholder and a content-bound token tied to a
video ID. They explicitly say the web client no longer uses the
session-bound type.

Binding a token to a video limits its content scope. Whether the verifier
also checks the session is a separate question. The sign-in anecdote
provides no evidence of a YouTube bypass.

## Implications for defenders

**Commercial interest.** [Abel discloses][correction] that he runs
ProksiAbel OÜ, which builds Proksimity, a commercial server-side traffic
identity assurance product. The recommendation below overlaps with that
business.

Separate the decision to continue a flow from the decision to grant access.
A browser check can raise the cost of automation even when it provides
little evidence of user identity. Evaluate its contribution alongside
session history and additional authentication. Measure both prevented
abuse and failed legitimate sign-ins. [Doerfler et al. (2019)][challenges]
measured both effects for login challenges at Google. Their study does
not identify how Google evaluated the 2021 request.

[correction]: https://tomabel.ee/disclosures/botguard-disassembled/
[prior]: https://pypi.org/pypi/captcha-harvester/1.0.1/json
[cypa]: https://github.com/dsekz/botguard-reverse/blob/63354a09d2cca1f3f95bfb155ad2c7710e637d6a/README.md?plain=1#L3-L15
[sample]: https://github.com/dsekz/botguard-reverse/blob/63354a09d2cca1f3f95bfb155ad2c7710e637d6a/README.md?plain=1#L145-L147
[handlers]: https://github.com/dsekz/botguard-reverse/blob/63354a09d2cca1f3f95bfb155ad2c7710e637d6a/README.md?plain=1#L135-L139
[timing]: https://github.com/dsekz/botguard-reverse/blob/63354a09d2cca1f3f95bfb155ad2c7710e637d6a/README.md?plain=1#L32-L36
[reader]: https://github.com/dsekz/botguard-reverse/blob/63354a09d2cca1f3f95bfb155ad2c7710e637d6a/README.md?plain=1#L123-L127
[getters]: https://github.com/dsekz/botguard-reverse/blob/63354a09d2cca1f3f95bfb155ad2c7710e637d6a/README.md?plain=1#L40-L59
[verify]: https://developers.google.com/recaptcha/docs/verify#token_restrictions
[bg]: https://github.com/LuanRT/BgUtils/blob/f842f8a14435a35800ff469d315bb1a7e6d7a64a/README.md?plain=1#L129-L131
[types]: https://github.com/LuanRT/BgUtils/blob/f842f8a14435a35800ff469d315bb1a7e6d7a64a/README.md?plain=1#L280-L294
[challenges]: https://research.google/pubs/evaluating-login-challenges-as-a-defense-against-account-takeover/
