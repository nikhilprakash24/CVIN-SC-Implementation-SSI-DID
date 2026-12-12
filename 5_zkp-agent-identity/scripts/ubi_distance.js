// ZK usage-based insurance (WP 6.2, M4): honest proofs, the committed fixture the Hardhat test verifies,
// the impossibility checks (over-limit / over-distance traces cannot produce a witness), and the scaling bench.
// OPT-IN: needs the build output of circuits/build_ubi_distance.sh (zkey, wasm are git-ignored).
//
//   node scripts/ubi_distance.js              # correctness checks (prove + verify in-process), M=10 (600 samples)
//   node scripts/ubi_distance.js --fixture    # + write fixtures/ubi_distance_zk.json
//   node scripts/ubi_distance.js --bench      # + fullProve/verify N=5 for every built size (M=1, 5, 10); prints JSON
//
// Condition M0 (in-process, no chain). Telemetry is SYNTHETIC (seeded urban drive), not EDR data.
const fs = require("fs");
const path = require("path");
const os = require("os");
const snarkjs = require("snarkjs");
const { ethers } = require("../../1_blockchain-identity/node_modules/ethers");
const { buildPoseidon } = require("circomlibjs");

const ROOT = path.resolve(__dirname, "..");
const ART = path.join(ROOT, "artifacts/ubi_distance");
const FIXTURE = path.join(ROOT, "fixtures/ubi_distance_zk.json");
const R = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;
const SIZES = { 1: 0, 5: 3, 10: 4 };          // minutes -> tree depth
const WINDOW_START = 29_400_000;              // minute index (block.timestamp / 60), Nov 2025
const LIMIT_KMH = 50;                          // urban limit; cap = 70 km/h = 1944.4 cm/s
const MAX_DIST_CM = 1_000_000;                 // policy bound D for this window: 10 km

const field = (label) => BigInt(ethers.keccak256(ethers.toUtf8Bytes(label))) % R;
const median = (xs) => { const s = [...xs].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const r1 = (x) => Math.round(x * 10) / 10;

// Deterministic synthetic urban speed profile (cm/s): cruise with stops, never above `peakKmh`.
function trace(seed, n, peakKmh) {
  const out = []; let v = 0; let x = Number(field(`ubi-trace|${seed}`) % 1000003n);
  const rnd = () => { x = (x * 48271) % 2147483647; return x / 2147483647; };
  for (let i = 0; i < n; i++) {
    const phase = i % 120;                       // 2-minute cycle: 90 s driving, 30 s stopped at a light
    const target = phase < 90 ? (peakKmh - 15 + 15 * rnd()) / 3.6 : 0;
    v += Math.max(-3, Math.min(2, target - v));  // m/s, bounded accel/brake
    out.push(Math.max(0, Math.round(v * 100)));
  }
  return out;
}

async function ctx() {
  const poseidon = await buildPoseidon();
  const H = (xs) => poseidon.F.toObject(poseidon(xs));
  function minuteLeaf(minute, salt, s) {
    let h = H([BigInt(minute), salt, ...s.slice(0, 14).map(BigInt)]);
    let k = 14;
    for (let b = 1; b < 5; b++) {
      const blk = [];
      for (let j = 0; j < 15; j++, k++) blk.push(k < 60 ? BigInt(s[k]) : 0n);
      h = H([h, ...blk]);
    }
    return h;
  }
  function commit(speed, salts, start, depth) {
    const M = salts.length, W = 1 << depth;
    let level = [];
    for (let k = 0; k < W; k++) level.push(k < M ? minuteLeaf(start + k, salts[k], speed.slice(60 * k, 60 * k + 60)) : 0n);
    while (level.length > 1) { const nx = []; for (let i = 0; i < level.length; i += 2) nx.push(H([level[i], level[i + 1]])); level = nx; }
    return level[0];
  }
  return { commit };
}

function arts(M) {
  const dir = M === 10 ? ART : path.join(ART, `bench_M${M}`);
  return { wasm: path.join(dir, "ubi_distance.wasm"), zkey: path.join(dir, "ubi_distance_final.zkey"), vkey: path.join(dir, "verification_key.json") };
}

function mkInput(c, { vehicle, M, speed, periodId, D = MAX_DIST_CM, L = LIMIT_KMH, start = WINDOW_START }) {
  const salts = Array.from({ length: M }, (_, k) => field(`ubi-salt|${vehicle}|${start + k}`));
  const root = c.commit(speed, salts, start, SIZES[M]);
  return {
    root, distanceCm: speed.reduce((a, b) => a + b, 0), maxKmh: Math.max(...speed) * 0.036,
    input: {
      speed: speed.map(String), salt: salts.map(String), telemetryRoot: String(root), windowStartMinute: String(start),
      maxDistanceCm: String(D), speedLimitKmh: String(L), periodId: String(periodId),
    },
  };
}

async function tryProve(input, M) {
  const a = arts(M);
  try { return { ok: true, ...(await snarkjs.groth16.fullProve(input, a.wasm, a.zkey)) }; }
  catch (e) { return { ok: false, error: String(e.message || e).split("\n")[0].slice(0, 200) }; }
}

async function main() {
  const args = new Set(process.argv.slice(2));
  const c = await ctx();
  const M = 10, N = 600;
  const vkey = JSON.parse(fs.readFileSync(arts(M).vkey));
  const period = field("ubi-period|insurer-A|2025-11|challenge-7f3a");
  const period2 = field("ubi-period|insurer-A|2025-12|challenge-91c0");

  const A = mkInput(c, { vehicle: "V1", M, speed: trace("V1", N, 55), periodId: period });
  const B = mkInput(c, { vehicle: "V2", M, speed: trace("V2", N, 60), periodId: period2 });
  // Over-limit: V1's trace with one sample at 95 km/h (limit 50 + 20 = 70). The vehicle committed it honestly.
  const spd = trace("V1", N, 55); spd[333] = Math.round(95 / 0.036);
  const OVER = mkInput(c, { vehicle: "V1", M, speed: spd, periodId: period });
  // Over-distance: the same honest trace but a policy bound below the distance driven.
  const FAR = mkInput(c, { vehicle: "V1", M, speed: trace("V1", N, 55), periodId: period, D: 500_000 });
  // Lying about the trace: claim the clean trace but against the over-limit trace's anchored root.
  const LIE = { ...A.input, telemetryRoot: String(OVER.root) };

  const pa = await tryProve(A.input, M), pb = await tryProve(B.input, M);
  const po = await tryProve(OVER.input, M), pf = await tryProve(FAR.input, M), pl = await tryProve(LIE, M);
  const swap = [...pa.publicSignals]; swap[0] = String(B.root);
  const tamper = [...pa.publicSignals]; tamper[4] = String(BigInt(tamper[4]) + 1n);
  const checks = [
    ["honest V1 proof verifies", pa.ok && await snarkjs.groth16.verify(vkey, pa.publicSignals, pa.proof)],
    ["honest V2 proof verifies", pb.ok && await snarkjs.groth16.verify(vkey, pb.publicSignals, pb.proof)],
    ["public signals are [root, start, D, L, periodId]", pa.publicSignals.join() === [A.root, WINDOW_START, MAX_DIST_CM, LIMIT_KMH, period].map(String).join()],
    ["V1 proof against V2's root is rejected", !(await snarkjs.groth16.verify(vkey, swap, pa.proof))],
    ["V1 proof with a changed period id is rejected", !(await snarkjs.groth16.verify(vkey, tamper, pa.proof))],
    ["over-limit trace (95 km/h in a 50 zone): no witness", !po.ok],
    ["over-distance (D below distance driven): no witness", !pf.ok],
    ["clean samples against the over-limit trace's root: no witness", !pl.ok],
  ];
  let failed = 0;
  for (const [name, ok] of checks) { console.log(`${ok ? "PASS" : "FAIL"}  ${name}`); if (!ok) failed++; }

  if (args.has("--fixture")) {
    const man = JSON.parse(fs.readFileSync(path.join(ART, "MANIFEST.json")));
    const strip = (x) => ({ proof: x.proof, publicSignals: x.publicSignals });
    const fx = {
      note: "Synthetic fixture (WP 6.2, M4). Groth16 proofs made with the single-party, fixed-entropy (INSECURE) UBI keys; " +
        "the Hardhat test verifies them with the committed UBIGroth16Verifier, without proving. Regenerate: " +
        "bash circuits/build_ubi_distance.sh && node scripts/ubi_distance.js --fixture.",
      zkeySha256: man.files["artifacts/ubi_distance/ubi_distance_final.zkey"],
      verifierSha256: man.files["../1_blockchain-identity/contracts/Scenarios/UBIGroth16Verifier.sol"],
      samples: N, minutes: M, windowStartMinute: WINDOW_START, speedLimitKmh: LIMIT_KMH, maxDistanceCm: MAX_DIST_CM,
      publicSignalOrder: ["telemetryRoot", "windowStartMinute", "maxDistanceCm", "speedLimitKmh", "periodId"],
      proofs: {
        V1: { ...strip(pa), distanceCm: A.distanceCm, maxKmh: r1(A.maxKmh) },
        V2: { ...strip(pb), distanceCm: B.distanceCm, maxKmh: r1(B.maxKmh) },
      },
      impossible: {
        note: "No proof exists for these statements: snarkjs witness generation fails on the circuit's assert (recorded error).",
        overLimit: { telemetryRoot: String(OVER.root), sampleIndex: 333, speedCms: spd[333], speedKmh: r1(spd[333] * 0.036),
          capKmh: LIMIT_KMH + 20, speedCmsSha256: ethers.sha256(ethers.toUtf8Bytes(spd.join(","))), witness: po.ok ? "PRODUCED" : "FAILED", error: po.error },
        overDistance: { maxDistanceCm: 500_000, distanceCm: FAR.distanceCm, witness: pf.ok ? "PRODUCED" : "FAILED", error: pf.error },
        wrongRoot: { telemetryRoot: String(OVER.root), witness: pl.ok ? "PRODUCED" : "FAILED", error: pl.error },
      },
    };
    fs.writeFileSync(FIXTURE, JSON.stringify(fx, null, 2) + "\n");
    console.log(`wrote ${path.relative(process.cwd(), FIXTURE)}`);
  }

  if (args.has("--bench")) {
    const rows = [];
    for (const m of [1, 5, 10]) {
      const a = arts(m);
      if (!fs.existsSync(a.zkey)) { console.log(`skip M=${m}: not built`); continue; }
      const vk = JSON.parse(fs.readFileSync(a.vkey));
      const inp = mkInput(c, { vehicle: "V1", M: m, speed: trace("V1", 60 * m, 55), periodId: period }).input;
      await snarkjs.groth16.fullProve(inp, a.wasm, a.zkey); // warm-up
      const pm = [], vm = []; let last;
      for (let i = 0; i < 5; i++) { const t0 = process.hrtime.bigint(); last = await snarkjs.groth16.fullProve(inp, a.wasm, a.zkey); pm.push(Number(process.hrtime.bigint() - t0) / 1e6); }
      for (let i = 0; i < 5; i++) { const t0 = process.hrtime.bigint(); await snarkjs.groth16.verify(vk, last.publicSignals, last.proof); vm.push(Number(process.hrtime.bigint() - t0) / 1e6); }
      const info = fs.readFileSync(path.join(path.dirname(a.zkey), "circuit_info.txt"), "utf8");
      rows.push({ minutes: m, samples: 60 * m, info: info.trim().split("\n"), prove_ms_median: r1(median(pm)), prove_ms_min: r1(Math.min(...pm)), prove_ms_max: r1(Math.max(...pm)), verify_ms_median: r1(median(vm)), zkey_bytes: fs.statSync(a.zkey).size });
    }
    console.log(JSON.stringify({ condition: "M0 in-process, snarkjs 0.7.6 groth16.fullProve (witness + proof), N=5 after 1 warm-up", host: `${os.cpus()[0].model} x${os.cpus().length}, ${os.arch()}, Node ${process.version}`, rows }, null, 2));
  }
  process.exit(failed ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
