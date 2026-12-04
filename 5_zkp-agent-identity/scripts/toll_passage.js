// Toll passage (WP 2.1, P5): honest proofs, the committed fixture the Hardhat test verifies, and timings.
// OPT-IN: needs the build output of circuits/build_toll_passage.sh (zkey, wasm are git-ignored).
//
//   node scripts/toll_passage.js             # correctness checks (prove + verify in-process)
//   node scripts/toll_passage.js --fixture   # + write fixtures/toll_passage_zk.json (proofs + public signals)
//   node scripts/toll_passage.js --bench     # + fullProve N=12 and verify N=12; prints medians (no result file)
//
// Condition M0 (in-process, no chain). The gantry addresses are Hardhat's default accounts #1 and #2 and the
// chain id is 31337: the ticket hash binds them, so the fixture only verifies on a Hardhat network.
const fs = require("fs");
const path = require("path");
const os = require("os");
const snarkjs = require("snarkjs");
const { ethers } = require("../../1_blockchain-identity/node_modules/ethers");
const { buildPoseidon } = require("circomlibjs");

const ROOT = path.resolve(__dirname, "..");
const ART = path.join(ROOT, "artifacts/toll_passage");
const WASM = path.join(ART, "toll_passage.wasm");
const ZKEY = path.join(ART, "toll_passage_final.zkey");
const VKEY = JSON.parse(fs.readFileSync(path.join(ART, "verification_key.json")));
const FIXTURE = path.join(ROOT, "fixtures/toll_passage_zk.json");
const R = 21888242871839275222246405745257275088548364400416034343698204186575808495617n; // BN254 scalar field r
const DEPTH = 16;
const CHAIN_ID = 31337n;
const GANTRY_A = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"; // Hardhat account #1
const GANTRY_B = "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC"; // Hardhat account #2
const CLASS = { CAR: 1, EV: 2 };

const field = (label) => BigInt(ethers.keccak256(ethers.toUtf8Bytes(label))) % R;
const median = (xs) => { const s = [...xs].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const q = (xs, p) => { const s = [...xs].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * (s.length - 1)))]; };

// Same formula as CVINTollCorridorZK.ticketHash.
function ticketHash(gantry, corridorId, epoch, vehicleClass, tripSalt) {
  const enc = ethers.AbiCoder.defaultAbiCoder().encode(
    ["uint256", "address", "uint256", "uint256", "uint8", "uint256"],
    [CHAIN_ID, gantry, corridorId, epoch, vehicleClass, tripSalt]);
  return BigInt(ethers.keccak256(enc)) >> 8n;
}

async function context() {
  const poseidon = await buildPoseidon();
  const H = (xs) => poseidon.F.toObject(poseidon(xs));
  const zeros = [0n];
  for (let d = 0; d < DEPTH; d++) zeros.push(H([zeros[d], zeros[d]]));
  // Sparse fixed-depth tree: leaves at indices 0..n-1, the rest zero.
  function tree(leaves) {
    const levels = [leaves.slice()];
    for (let d = 0; d < DEPTH; d++) {
      const cur = levels[d], nxt = [];
      for (let i = 0; i < Math.max(1, Math.ceil(cur.length / 2)); i++) {
        nxt.push(H([cur[2 * i] ?? zeros[d], cur[2 * i + 1] ?? zeros[d]]));
      }
      levels.push(nxt);
    }
    const root = levels[DEPTH][0];
    function proof(idx) {
      const p = [], bits = [];
      for (let d = 0; d < DEPTH; d++) {
        p.push(levels[d][idx ^ 1] ?? zeros[d]);
        bits.push(BigInt(idx & 1));
        idx >>= 1;
      }
      return { path: p, bits };
    }
    return { root, proof };
  }
  return { H, tree, idLeaf: (s) => H([s]), noteLeaf: (n) => H([n, 1n]) };
}

async function scenario() {
  const ctx = await context();
  const sec = (l) => field(`toll-zk|${l}`);
  // Identity groups (the ministry's per-class trees). V1 is a CAR; V3 an EV; the rest are other members.
  const carMembers = ["V1", "car-2", "car-3", "car-4"].map(sec);
  const evMembers = ["V3", "ev-2", "ev-3"].map(sec);
  const carTree = ctx.tree(carMembers.map(ctx.idLeaf));
  const evTree = ctx.tree(evMembers.map(ctx.idLeaf));
  // Two later CAR roots (new members joined): proofs against carTree.root then become stale.
  const carTree2 = ctx.tree([...carMembers, sec("car-5")].map(ctx.idLeaf));
  const carTree3 = ctx.tree([...carMembers, sec("car-5"), sec("car-6")].map(ctx.idLeaf));
  // Credit notes: (class, epoch) trees, leaves in deposit order.
  const n = (l) => sec(`note|${l}`);
  const credit = {
    car100: [n("V1-a"), n("V1-b"), n("car-2-a")],
    car101: [n("car-3-a"), n("V1-c")],
    ev100: [n("V3-a")],
  };
  const trees = Object.fromEntries(Object.entries(credit).map(([k, v]) => [k, ctx.tree(v.map(ctx.noteLeaf))]));
  const groups = { CAR: { members: carMembers, tree: carTree }, EV: { members: evMembers, tree: evTree } };

  function input({ who, cls, noteSet, noteIdx, corridorId, epoch, gantry, salt }) {
    const g = groups[cls];
    const idIdx = g.members.indexOf(sec(who));
    const idp = g.tree.proof(idIdx);
    const np = trees[noteSet].proof(noteIdx);
    const tripSalt = sec(`trip-salt|${salt}`);
    const th = ticketHash(gantry, corridorId, epoch, CLASS[cls], tripSalt);
    return {
      meta: { who, vehicleClass: CLASS[cls], corridorId: String(corridorId), epoch: String(epoch), gantry, tripSalt: String(tripSalt), noteSet, noteIdx },
      input: {
        secret: String(sec(who)), idPath: idp.path.map(String), idIdx: idp.bits.map(String),
        noteSecret: String(credit[noteSet][noteIdx]), notePath: np.path.map(String), noteIdx: np.bits.map(String),
        idRoot: String(g.tree.root), noteRoot: String(trees[noteSet].root),
        corridorId: String(corridorId), epoch: String(epoch), ticketHash: String(th),
      },
    };
  }
  const trips = {
    trip1: input({ who: "V1", cls: "CAR", noteSet: "car100", noteIdx: 0, corridorId: 1, epoch: 100, gantry: GANTRY_A, salt: "t1" }),
    trip2: input({ who: "V1", cls: "CAR", noteSet: "car101", noteIdx: 1, corridorId: 1, epoch: 101, gantry: GANTRY_B, salt: "t2" }),
    replay: input({ who: "V1", cls: "CAR", noteSet: "car100", noteIdx: 1, corridorId: 1, epoch: 100, gantry: GANTRY_B, salt: "t3" }),
    corridor2: input({ who: "V1", cls: "CAR", noteSet: "car100", noteIdx: 1, corridorId: 2, epoch: 100, gantry: GANTRY_A, salt: "t4" }),
    exhausted: input({ who: "V1", cls: "CAR", noteSet: "car100", noteIdx: 0, corridorId: 3, epoch: 100, gantry: GANTRY_A, salt: "t5" }),
    ev: input({ who: "V3", cls: "EV", noteSet: "ev100", noteIdx: 0, corridorId: 1, epoch: 100, gantry: GANTRY_A, salt: "t6" }),
  };
  return {
    ctx, trips, credit: Object.fromEntries(Object.entries(credit).map(([k, v]) => [k, { commitments: v.map((x) => String(ctx.noteLeaf(x))), root: String(trees[k].root) }])),
    idRoots: { CAR: [carTree.root, carTree2.root, carTree3.root].map(String), EV: [String(evTree.root)] },
    expectNullifier: (who, c, e) => String(ctx.H([sec(who), BigInt(c), BigInt(e)])),
  };
}

const prove = (input) => snarkjs.groth16.fullProve(input, WASM, ZKEY);
async function proves(input) { try { await prove(input); return true; } catch (_) { return false; } }

async function main() {
  const args = new Set(process.argv.slice(2));
  const sc = await scenario();
  const out = {};
  for (const [name, t] of Object.entries(sc.trips)) {
    const { proof, publicSignals } = await prove(t.input);
    out[name] = { ...t.meta, proof, publicSignals, ok: await snarkjs.groth16.verify(VKEY, publicSignals, proof) };
  }
  const tamper = [...out.trip1.publicSignals]; tamper[6] = (BigInt(tamper[6]) + 1n).toString();
  const checks = [
    ["every honest proof verifies", Object.values(out).every((o) => o.ok === true)],
    ["nullifier is Poseidon(secret, corridorId, epoch)", out.trip1.publicSignals[0] === sc.expectNullifier("V1", 1, 100)],
    ["replay (same corridor, epoch) gives the same passage nullifier", out.replay.publicSignals[0] === out.trip1.publicSignals[0]],
    ["exhausted reuses trip1's note nullifier", out.exhausted.publicSignals[1] === out.trip1.publicSignals[1]],
    // idRoot (index 2) and corridorId (index 4) are the same for every CAR on corridor 1 by design
    ["trip1 and trip2 share no public signal except idRoot and corridorId",
      out.trip1.publicSignals.every((s, i) => i === 2 || i === 4 || !out.trip2.publicSignals.includes(s))],
    ["a changed ticket hash fails verification", !(await snarkjs.groth16.verify(VKEY, tamper, out.trip1.proof))],
    ["a non-member secret cannot prove", !(await proves({ ...sc.trips.trip1.input, secret: String(field("toll-zk|stranger")) }))],
    ["a fabricated credit note cannot prove", !(await proves({ ...sc.trips.trip1.input, noteSecret: String(field("toll-zk|note|forged")) }))],
  ];
  let failed = 0;
  for (const [name, ok] of checks) { console.log(`${ok ? "PASS" : "FAIL"}  ${name}`); if (!ok) failed++; }

  if (args.has("--fixture")) {
    const manifest = JSON.parse(fs.readFileSync(path.join(ART, "MANIFEST.json")));
    const fx = {
      note: "Synthetic fixture (WP 2.1, P5). Groth16 proofs made with the single-party, fixed-entropy (INSECURE) toll-passage keys; " +
        "the Hardhat test verifies them with the committed TollPassageGroth16Verifier, without proving. Regenerate: " +
        "bash circuits/build_toll_passage.sh && node scripts/toll_passage.js --fixture.",
      chainId: String(CHAIN_ID), gantries: { A: GANTRY_A, B: GANTRY_B }, classes: CLASS,
      zkeySha256: manifest.files["artifacts/toll_passage/toll_passage_final.zkey"],
      verifierSha256: manifest.files["../1_blockchain-identity/contracts/Scenarios/TollPassageGroth16Verifier.sol"],
      idRoots: sc.idRoots, credit: sc.credit,
      publicSignalOrder: ["nullifier", "noteNullifier", "idRoot", "noteRoot", "corridorId", "epoch", "ticketHash"],
      trips: Object.fromEntries(Object.entries(out).map(([k, v]) => { const { ok, ...rest } = v; return [k, rest]; })),
    };
    fs.writeFileSync(FIXTURE, JSON.stringify(fx, null, 2) + "\n");
    console.log(`wrote ${path.relative(process.cwd(), FIXTURE)}`);
  }

  if (args.has("--bench")) {
    const N = 12;
    const input = sc.trips.trip1.input;
    await prove(input); // warm-up, not counted
    const proveMs = [], verifyMs = [];
    let last;
    for (let i = 0; i < N; i++) {
      const t0 = process.hrtime.bigint(); last = await prove(input); proveMs.push(Number(process.hrtime.bigint() - t0) / 1e6);
    }
    for (let i = 0; i < N; i++) {
      const t0 = process.hrtime.bigint(); await snarkjs.groth16.verify(VKEY, last.publicSignals, last.proof);
      verifyMs.push(Number(process.hrtime.bigint() - t0) / 1e6);
    }
    const r = (x) => Math.round(x * 10) / 10;
    console.log(JSON.stringify({
      condition: "M0 in-process, snarkjs groth16.fullProve (witness + proof), single Node process",
      host: `${os.cpus()[0].model} x${os.cpus().length}, ${os.arch()}, Node ${process.version}`,
      N, prove_ms: { median: r(median(proveMs)), p25: r(q(proveMs, 0.25)), p75: r(q(proveMs, 0.75)), min: r(Math.min(...proveMs)), max: r(Math.max(...proveMs)) },
      verify_ms: { median: r(median(verifyMs)), p25: r(q(verifyMs, 0.25)), p75: r(q(verifyMs, 0.75)) },
      h8_time: median(proveMs) <= 2000 ? "PASS" : "FAIL",
    }, null, 2));
  }
  process.exit(failed ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
