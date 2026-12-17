// WP 2.3 (P4) BBS feasibility driver.
// Reads {"claims": {...}, "n": 30} as JSON on stdin, writes one JSON report on stdout.
// Library: @digitalbazaar/bbs-signatures 3.1.0 (pure JS on @noble/curves), ciphersuite
// BLS12-381-SHA-256. Every check below is computed; nothing is hardcoded as passing.
import * as bbs from '@digitalbazaar/bbs-signatures';
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
import {fileURLToPath} from 'node:url';
import path from 'node:path';

const CS = bbs.CIPHERSUITES.BLS12381_SHA256;
const te = new TextEncoder();
const hex = h => Uint8Array.from(Buffer.from(h.replace(/\s+/g, ''), 'hex'));
const here = path.dirname(fileURLToPath(import.meta.url));

// Claims -> BBS messages: one message per claim, sorted by key, "key=<JSON value>".
// This is a simplified encoding, NOT the bbs-2023 RDF N-Quad encoding (see results note).
function claimsToMessages(claims) {
  const keys = Object.keys(claims).sort();
  return {keys, messages: keys.map(k => te.encode(`${k}=${JSON.stringify(claims[k])}`))};
}

function longestCommonSubstring(a, b) {
  let best = 0;
  let prev = new Uint16Array(b.length + 1);
  for(let i = 1; i <= a.length; i++) {
    const cur = new Uint16Array(b.length + 1);
    for(let j = 1; j <= b.length; j++) {
      if(a[i - 1] === b[j - 1]) {
        cur[j] = prev[j - 1] + 1;
        if(cur[j] > best) best = cur[j];
      }
    }
    prev = cur;
  }
  return best;
}

function contains(hay, needle) {
  return Buffer.from(hay).indexOf(Buffer.from(needle)) !== -1;
}

const median = xs => {
  const s = [...xs].sort((x, y) => x - y);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};

async function timeit(n, fn) {
  const t = [];
  for(let i = 0; i < n; i++) {
    const t0 = performance.now();
    await fn();
    t.push(performance.now() - t0);
  }
  return {n, median_ms: +median(t).toFixed(3), min_ms: +Math.min(...t).toFixed(3),
    max_ms: +Math.max(...t).toFixed(3)};
}

// Conformance against draft-irtf-cfrg-bbs-signatures-12 section 8.4 (BLS12-381-SHA-256).
async function conformance() {
  const v = JSON.parse(readFileSync(path.join(here, 'fixtures', 'draft12_sha256_vectors.json')));
  const sk = hex(v.SK);
  const pk = await bbs.secretKeyToPublicKey({secretKey: sk, ciphersuite: CS});
  const messages = v.messages.map(hex);
  const header = hex(v.header);
  const sig = await bbs.sign({secretKey: sk, publicKey: pk, header, messages, ciphersuite: CS});
  const disclosedIdx = v.proof.revealed_indexes;
  const proof = hex(v.proof.proof);
  const ph = hex(v.proof.presentation_header);
  const proofOk = await bbs.verifyProof({publicKey: pk, proof, header, presentationHeader: ph,
    disclosedMessages: disclosedIdx.map(i => messages[i]), disclosedMessageIndexes: disclosedIdx,
    ciphersuite: CS});
  return {
    source: v.source,
    pk_matches_vector: Buffer.from(pk).equals(Buffer.from(hex(v.PK))),
    signature_matches_vector: Buffer.from(sig).equals(Buffer.from(hex(v.signature))),
    vector_proof_verifies: proofOk,
    vector_proof_len: proof.length
  };
}

async function main() {
  const input = JSON.parse(readFileSync(0, 'utf8'));
  const n = input.n ?? 30;
  const {keys, messages} = claimsToMessages(input.claims);
  const header = te.encode('VehicleBirthCertificate|issuer=' + input.claims.manufacturerDid);
  const {secretKey, publicKey} = await bbs.generateKeyPair({ciphersuite: CS});
  const signature = await bbs.sign({secretKey, publicKey, header, messages, ciphersuite: CS});
  const sigOk = await bbs.verifySignature({publicKey, signature, header, messages, ciphersuite: CS});

  const disclosed = ['make', 'year'].map(k => keys.indexOf(k)).sort((a, b) => a - b);
  const discMsgs = disclosed.map(i => messages[i]);
  const ph1 = te.encode('verifier-A|nonce-1');
  const ph2 = te.encode('verifier-B|nonce-2');
  const derive = ph => bbs.deriveProof({publicKey, signature, header, messages,
    presentationHeader: ph, disclosedMessageIndexes: disclosed, ciphersuite: CS});
  const verify = (proof, ph, msgs = discMsgs, idx = disclosed) => bbs.verifyProof({publicKey,
    proof, header, presentationHeader: ph, disclosedMessages: msgs,
    disclosedMessageIndexes: idx, ciphersuite: CS});

  const p1 = await derive(ph1);
  const p2 = await derive(ph2);
  const tampered = [...discMsgs];
  tampered[discMsgs.findIndex((_, j) => keys[disclosed[j]] === 'year')] = te.encode('year=2025');
  // Signature layout (draft-12 sec 3.5): A (48-byte compressed G1) || e (32-byte scalar).
  const sigA = signature.slice(0, 48);
  const sigE = signature.slice(48);
  const flipped = Uint8Array.from(p1); flipped[100] ^= 0x01;

  const checks = {
    signature_verifies: sigOk,
    proof1_verifies: await verify(p1, ph1),
    proof2_verifies: await verify(p2, ph2),
    proofs_differ: !Buffer.from(p1).equals(Buffer.from(p2)),
    proofs_longest_common_substring_bytes: longestCommonSubstring(p1, p2),
    proofs_contain_signature: contains(p1, signature) || contains(p2, signature),
    proofs_contain_sig_A: contains(p1, sigA) || contains(p2, sigA),
    proofs_contain_sig_e: contains(p1, sigE) || contains(p2, sigE),
    proofs_contain_hidden_vin_bytes: contains(p1, te.encode(input.claims.vin)) ||
      contains(p2, te.encode(input.claims.vin)),
    // negative cells: each must be false
    neg_tampered_disclosed_year_verifies: await verify(p1, ph1, tampered),
    neg_proof1_under_ph2_verifies: await verify(p1, ph2),
    neg_proof2_under_ph1_verifies: await verify(p2, ph1),
    neg_bitflipped_proof_verifies: await verify(flipped, ph1).catch(() => false),
    neg_claims_hidden_index_as_disclosed_verifies: await verify(p1, ph1,
      [...discMsgs, messages[keys.indexOf('vin')]],
      [...disclosed, keys.indexOf('vin')].sort((a, b) => a - b)).catch(() => false),
  };

  // Proof size vs hidden-message count (10 messages total -> pad claims set to 10).
  const L = 10;
  const msgs10 = Array.from({length: L}, (_, i) => i < messages.length ? messages[i] :
    te.encode(`pad${i}=null`));
  const sig10 = await bbs.sign({secretKey, publicKey, header, messages: msgs10, ciphersuite: CS});
  const sizes = [];
  for(let hidden = 0; hidden <= 8; hidden++) {
    const idx = Array.from({length: L - hidden}, (_, i) => i + hidden);
    const pr = await bbs.deriveProof({publicKey, signature: sig10, header, messages: msgs10,
      presentationHeader: ph1, disclosedMessageIndexes: idx, ciphersuite: CS});
    const ok = await bbs.verifyProof({publicKey, proof: pr, header, presentationHeader: ph1,
      disclosedMessages: idx.map(i => msgs10[i]), disclosedMessageIndexes: idx, ciphersuite: CS});
    sizes.push({hidden, proof_bytes: pr.length, verifies: ok,
      draft12_layout_272_plus_32u: 272 + 32 * hidden, cited_368_plus_32u: 368 + 32 * hidden});
  }

  const timing = {
    sign: await timeit(n, () => bbs.sign({secretKey, publicKey, header, messages, ciphersuite: CS})),
    proof_gen: await timeit(n, () => derive(ph1)),
    proof_verify: await timeit(n, () => verify(p1, ph1)),
  };

  const report = {
    library: '@digitalbazaar/bbs-signatures@3.1.0', ciphersuite: CS, node: process.version,
    message_count: messages.length, message_keys: keys, disclosed_keys: disclosed.map(i => keys[i]),
    signature_bytes: signature.length, proof_bytes: p1.length,
    conformance: await conformance(), checks, sizes, timing
  };
  report.all_ok = report.conformance.pk_matches_vector && report.conformance.signature_matches_vector &&
    report.conformance.vector_proof_verifies && checks.signature_verifies && checks.proof1_verifies &&
    checks.proof2_verifies && checks.proofs_differ && !checks.proofs_contain_signature &&
    !checks.proofs_contain_sig_A && !checks.proofs_contain_sig_e &&
    !checks.proofs_contain_hidden_vin_bytes && checks.proofs_longest_common_substring_bytes < 8 &&
    Object.entries(checks).filter(([k]) => k.startsWith('neg_')).every(([, v]) => v === false) &&
    sizes.every(s => s.verifies && s.proof_bytes === s.draft12_layout_272_plus_32u);
  process.stdout.write(JSON.stringify(report, null, 2) + '\n');
  process.exitCode = report.all_ok ? 0 : 1;
}

main().catch(e => { console.error(e); process.exitCode = 2; });
