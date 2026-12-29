window.LAB_ROUTES = [
 {
  "id": "committee",
  "name": "Whole committee",
  "who": "A mixed committee or a first meeting. Nobody needs the detail yet.",
  "minutes": 6,
  "open": "Vehicles tell each other where they are ten times a second. This work asks who signed each message, and what it costs to check.",
  "stops": [
   {
    "ex": "e1",
    "depth": "walk",
    "say": "Every line is a real signature checked in this browser. Thick lines are strangers meeting. After that the check is one cached signature.",
    "cite": [
     "ssi_cold",
     "ssi_warm",
     "pki_warm"
    ],
    "ask": "Is that fast enough for safety messages?",
    "answer": "The message budget is 100 ms. The cached check is well under a millisecond on both stacks, so identity is not what limits the rate."
   },
   {
    "ex": "r4",
    "depth": "walk",
    "say": "This is a real SUMO run. The emergency vehicle is granted green at three signals. The intruder asks for the same and is refused every time.",
    "cite": [
     "h7_main",
     "h7_save",
     "h8a"
    ],
    "ask": "What stops anyone claiming to be an ambulance?",
    "answer": "The role is inside a credential signed by an issuer the signal trusts. A valid vehicle without that role is refused, and so is a credential from an unknown issuer."
   },
   {
    "ex": "e2",
    "depth": "walk",
    "say": "Four attacks. Three are refused. The fourth, a relayed genuine message, is accepted, and the thesis reports it as a finding.",
    "cite": [
     "h4"
    ],
    "ask": "Why show an attack that works?",
    "answer": "Because it marks the edge of what identity can do. The relayed message is genuine and fresh, so no identity check can refuse it."
   },
   {
    "ex": "e3",
    "depth": "walk",
    "say": "When a vehicle is revoked, receivers keep trusting it until their next status check. The check interval is the knob.",
    "cite": [
     "k10",
     "k30",
     "h6"
    ],
    "ask": "What is the right interval?",
    "answer": "It is a trade between exposure and cost. The exposure is always below the interval. With no re-check it never ends, which is the recorded failure."
   },
   {
    "ex": "e14",
    "depth": "walk",
    "say": "This last one is not the browser engine. It replays a trace written by the Python harness, and the counters equal the file.",
    "cite": [],
    "ask": "How much of what we saw is measured?",
    "answer": "The tables under each exhibit are measured results with their source file. The moving pictures are illustrations, except the replays, which are single recorded runs."
   }
  ],
  "close": "Three things to remember: identity costs well under a millisecond once cached, role credentials decide who may send what, and revocation exposure is bounded by the re-check interval."
 },
 {
  "id": "security",
  "name": "Security examiner",
  "who": "A professor of security or applied cryptography. Expect questions about the threat model and about what is not defended.",
  "minutes": 12,
  "open": "I will show each attack against the real verification path, then the two that identity does not stop.",
  "stops": [
   {
    "ex": "e2",
    "depth": "bench",
    "say": "A self-issued credential fails the issuer check. A changed field fails the signature. A replay fails the receiver's memory of the message. The relay passes.",
    "cite": [
     "h4",
     "i2"
    ],
    "ask": "Is the relay a flaw in your design?",
    "answer": "It is a limit of any signature-based identity layer. The message is authentic and inside the freshness window. Refusing it needs a position or distance check, which is outside this layer."
   },
   {
    "ex": "e3",
    "depth": "bench",
    "say": "Receivers cache the sender's key and re-read its status every k messages. Exposure after revocation is below k for each receiver.",
    "cite": [
     "k10",
     "k30",
     "i3_k5",
     "kv_K-1",
     "h6"
    ],
    "ask": "Is the bound proven or observed?",
    "answer": "Observed, against a stated bound. The sweep ran every interval and the worst receiver stayed below it in every run."
   },
   {
    "ex": "r1",
    "depth": "walk",
    "say": "The same thing on real SUMO. With a re-check every ten messages the revoked truck is refused within a few messages. With none it is accepted to the end.",
    "cite": [
     "k10",
     "h6",
     "h4_C1"
    ],
    "ask": "Why does the no re-check arm exist?",
    "answer": "It is the control. It shows that the refusal comes from the status check and not from anything else in the run."
   },
   {
    "ex": "e8",
    "depth": "walk",
    "say": "A signal message carries two signatures: the controller's and the roadside unit's. A real vehicle with a valid credential is still refused, because its credential has no roadside role.",
    "cite": [
     "i1",
     "i5",
     "h4_C3"
    ],
    "ask": "Where is the permission decided?",
    "answer": "In the credential. It lists the message types its holder may sign, and the receiver checks the list."
   },
   {
    "ex": "e4",
    "depth": "bench",
    "say": "During migration a message can carry both signatures. If the two disagree, a dual receiver flags it where a single-stack receiver would accept.",
    "cite": [
     "x4_ratio",
     "x4_detect"
    ],
    "ask": "Why is the browser ratio so low?",
    "answer": "The browser checks certificates in native code and credentials in script. The measured ratio is the one in the table."
   },
   {
    "ex": "e5",
    "depth": "walk",
    "say": "A passive listener can follow a vehicle that keeps one decentralized identifier. Certificate vehicles rotate theirs.",
    "cite": [
     "pseudo"
    ],
    "ask": "So the new scheme is worse for privacy?",
    "answer": "With one identifier, yes, and the thesis says so. A pseudonym pool removes the link in the measurements, but its gas cost did not meet the threshold."
   }
  ],
  "close": "Refused: forged, altered, replayed and wrong-role messages. Not refused by identity: relay. Open cost: unlinkable identifiers."
 },
 {
  "id": "transport",
  "name": "Transportation and V2X examiner",
  "who": "A professor of transportation, vehicular networks or control. Expect questions about the traffic model and the radio.",
  "minutes": 12,
  "open": "Six driving scenarios run on SUMO with every message signed and verified. I will show three as recorded runs.",
  "stops": [
   {
    "ex": "r4",
    "depth": "walk",
    "say": "A three-signal corridor. Each controller verifies the emergency role before it changes phase.",
    "cite": [
     "h7_main",
     "h7_none",
     "h7_save",
     "h8c"
    ],
    "ask": "What does priority cost the cross streets?",
    "answer": "The recorded extra wait is in the table. It was measured for the case where every request is accepted."
   },
   {
    "ex": "r3",
    "depth": "walk",
    "say": "One intersection. The roadside unit broadcasts phase and map messages. Four kinds of forged signal message are refused, each for a different reason.",
    "cite": [
     "h1_C3_SPAT_SSI",
     "h4_C3"
    ],
    "ask": "Is there a radio model?",
    "answer": "No. Delivery is in-process to every receiver in range, with no channel and no medium access. The traces state this in their header."
   },
   {
    "ex": "r2",
    "depth": "walk",
    "say": "A hard-braking warning on a highway. Followers verify it before acting. Replayed and altered copies are refused.",
    "cite": [
     "h4_C2"
    ],
    "ask": "Does verification delay the warning?",
    "answer": "The identity check is a small share of the message budget. No timing is quoted from this replay, because it is a single run on a shared host."
   },
   {
    "ex": "r1",
    "depth": "walk",
    "say": "A platoon with thirty control messages a second and a ten millisecond budget, the tightest case.",
    "cite": [
     "h1_C1_PCM_SSI",
     "k10"
    ],
    "ask": "Why is the platoon the hard case?",
    "answer": "Its budget is ten times smaller than a safety message's, so identity takes a visible share of it."
   },
   {
    "ex": "r6",
    "depth": "walk",
    "say": "The load case: a full grid. First contacts keep arriving as vehicles meet at corners.",
    "cite": [
     "h2_C6_SSI",
     "h2_C6_PKI",
     "h10"
    ],
    "ask": "Does it hold at this density?",
    "answer": "Not fully. The SSI headroom on the grid is below its threshold, and the thesis records that as a failure."
   }
  ],
  "close": "Role credentials change who may command infrastructure. The traffic effects are measured on SUMO. The radio is not modelled."
 },
 {
  "id": "systems",
  "name": "Systems and ledger examiner",
  "who": "A professor of distributed systems or blockchains. Expect questions about what is on the ledger and when it is read.",
  "minutes": 10,
  "open": "The ledger is the slow path. Messages are checked without touching it.",
  "stops": [
   {
    "ex": "e1",
    "depth": "bench",
    "say": "On first contact a receiver checks the credential, its status and the signature. After that it keeps the key and checks one signature.",
    "cite": [
     "ssi_cold",
     "ssi_warm",
     "pki_cold",
     "pki_warm"
    ],
    "ask": "Is the ledger read for every message?",
    "answer": "No. Status is read at first contact and then every k messages. That interval is the only link between message rate and ledger load."
   },
   {
    "ex": "e12",
    "depth": "walk",
    "say": "A vehicle's life as registry events. Each role may attest only certain events. The wrong role, or the right role from an unregistered signer, is refused.",
    "cite": [
     "mobi_CVIN-Combined",
     "mobi_MOBI-VID-V2",
     "mobi_ERC-1056"
    ],
    "ask": "Where do the role rules come from?",
    "answer": "From the registry contract. The exhibit applies the same role table and checks a real signature."
   },
   {
    "ex": "e13",
    "depth": "walk",
    "say": "A toll lane that takes a credential in place of a plate read. Suspended and revoked vehicles are turned away on status.",
    "cite": [
     "x1_ssi",
     "x1_denied",
     "x1_read"
    ],
    "ask": "Is this in the test register?",
    "answer": "No. It is an experiment outside the register, and the table says so."
   },
   {
    "ex": "e3",
    "depth": "bench",
    "say": "Revocation is a ledger write. How fast it takes effect on the road depends on the receivers' re-check interval.",
    "cite": [
     "k10",
     "k30",
     "h9"
    ],
    "ask": "What does frequent re-checking cost?",
    "answer": "Headroom. The table gives the ratio kept on the grid with a re-check every ten messages."
   },
   {
    "ex": "r6",
    "depth": "walk",
    "say": "Under load the cost is first contacts, because each one is a full credential check.",
    "cite": [
     "h2_C6_SSI",
     "kv_K-4"
    ],
    "ask": "Where does it break?",
    "answer": "On the dense grid. Two checks there did not pass and are listed."
   }
  ],
  "close": "Writes are rare and on the ledger. Reads are cached and bounded by one knob. The dense grid is where the margin runs out."
 },
 {
  "id": "limits",
  "name": "What does not work",
  "who": "A sceptical examiner, or the limitations part of a defence. Every stop is a failure or a limit.",
  "minutes": 8,
  "open": "Here is everything in the lab that fails, is not defended, or is not modelled.",
  "stops": [
   {
    "ex": "e2",
    "depth": "walk",
    "say": "A relayed genuine message is accepted by vehicles out of the sender's range.",
    "cite": [],
    "ask": "What would fix it?",
    "answer": "A plausibility or distance check on position and time. It is outside the identity layer and outside this thesis."
   },
   {
    "ex": "e3",
    "depth": "bench",
    "say": "With no status re-check a revoked vehicle is trusted without end.",
    "cite": [
     "h6"
    ],
    "ask": "Was that expected?",
    "answer": "It is the control arm. The register records it as a failed check, and the fix is the re-check interval."
   },
   {
    "ex": "e5",
    "depth": "walk",
    "say": "A vehicle with one decentralized identifier can be followed by a listener.",
    "cite": [
     "pseudo"
    ],
    "ask": "Is there a remedy?",
    "answer": "A pool of identifiers. It passed on linkability and failed on gas cost."
   },
   {
    "ex": "e11",
    "depth": "bench",
    "say": "On the dense grid the SSI stack's headroom is below the threshold.",
    "cite": [
     "h2_C6_SSI",
     "h2_C6_PKI",
     "kv_K-4"
    ],
    "ask": "How far below?",
    "answer": "The median is in the table beside the threshold. PKI passes on the same grid."
   },
   {
    "ex": "e4",
    "depth": "bench",
    "say": "The browser cannot reproduce the measured cost ratio of the dual stack. It shows the mechanism only.",
    "cite": [
     "x4_ratio"
    ],
    "ask": "Then why include it?",
    "answer": "To show the disagreement flag working. The cost is quoted from the measurement, not from the page."
   },
   {
    "ex": "r3",
    "depth": "walk",
    "say": "The replays are single runs with no radio channel. They show what happened, not how long it took.",
    "cite": [],
    "ask": "What would a radio model change?",
    "answer": "Loss and delay, so fewer deliveries and later ones. The identity checks themselves would not change."
   }
  ],
  "close": "Stated plainly: relay is not defended, one identifier is linkable, the dense grid misses its margin on SSI, and the radio is not modelled."
 }
];
