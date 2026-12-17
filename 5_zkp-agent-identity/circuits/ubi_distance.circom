pragma circom 2.1.6;

/*
 * Zero-knowledge usage-based insurance (WP 6.2, idea M4).
 *
 * Statement. "I know a window of M whole minutes of 1 Hz speed samples s[0..60M-1] (cm/s) and one salt per minute
 * such that
 *   (1) the Poseidon commitment of the window equals telemetryRoot, where
 *         minuteLeaf[k] = PoseidonChain(windowStartMinute + k, salt[k], s[60k .. 60k+59])
 *         telemetryRoot = binary Poseidon Merkle root over the minute leaves (padded with 0 to a power of two);
 *   (2) distance = sum_i s[i] * 1 s  <  maxDistanceCm   (fixed point: cm, dt = 1 s exactly at 1 Hz);
 *   (3) for every i: s[i] * 36 <= (speedLimitKmh + 20) * 1000, i.e. no sample exceeded the limit by more than
 *       20 km/h (1 km/h = 1000/36 cm/s; multiplied out so the comparison is exact integer arithmetic);
 * bound to periodId (the insurer's challenge / billing period id)."
 *
 * Public inputs (snarkjs order): telemetryRoot, windowStartMinute, maxDistanceCm, speedLimitKmh, periodId.
 *
 * Commitment design (choice (a) of WP 6.2): the X8 EDR anchors per-minute KECCAK Merkle roots (CVINAnchorLog),
 * which are expensive in-circuit (~150k constraints per keccak-256). The EDR additionally anchors this Poseidon
 * window root, signed by the same ECU key. The link between the two commitments is the ECU's honesty, not a proof.
 *
 * Range checks: every speed is a 16-bit value (< 655.36 m/s, so the sum of 600 samples is < 2^26 and cannot wrap
 * the field); maxDistanceCm and speedLimitKmh are range-checked to 32 and 16 bits so the comparators are sound.
 *
 * Research artefact. Keys come from a single-party local setup with fixed entropy: INSECURE.
 */

include "../node_modules/circomlib/circuits/poseidon.circom";
include "../node_modules/circomlib/circuits/comparators.circom";
include "../node_modules/circomlib/circuits/bitify.circom";

// Poseidon sponge-like chain over 62 field elements: (minute, salt, 60 samples) in Poseidon(16) blocks.
// Block 0 absorbs 16 elements; blocks 1..4 absorb (previous digest, next 15 elements), zero padded.
template MinuteLeaf() {
    signal input minute;
    signal input salt;
    signal input s[60];
    signal output out;

    component h[5];
    h[0] = Poseidon(16);
    h[0].inputs[0] <== minute;
    h[0].inputs[1] <== salt;
    for (var j = 0; j < 14; j++) h[0].inputs[2 + j] <== s[j];
    var nxt = 14;
    for (var b = 1; b < 5; b++) {
        h[b] = Poseidon(16);
        h[b].inputs[0] <== h[b - 1].out;
        for (var j = 0; j < 15; j++) {
            if (nxt < 60) {
                h[b].inputs[1 + j] <== s[nxt];
            } else {
                h[b].inputs[1 + j] <== 0;
            }
            nxt++;
        }
    }
    out <== h[4].out;
}

template UBIDistance(M, DEPTH) {
    var N = 60 * M;
    var W = 1 << DEPTH;   // padded leaf count, W >= M

    // private
    signal input speed[N];
    signal input salt[M];
    // public
    signal input telemetryRoot;
    signal input windowStartMinute;
    signal input maxDistanceCm;
    signal input speedLimitKmh;
    signal input periodId;

    // range checks on public parameters
    component dBits = Num2Bits(32);
    dBits.in <== maxDistanceCm;
    component lBits = Num2Bits(16);
    lBits.in <== speedLimitKmh;
    signal capScaled;                       // (L + 20) * 1000, < 2^27
    capScaled <== (speedLimitKmh + 20) * 1000;

    // (2) and (3): per-sample range check, speed cap, running sum
    component sBits[N];
    component cap[N];
    signal acc[N + 1];
    acc[0] <== 0;
    for (var i = 0; i < N; i++) {
        sBits[i] = Num2Bits(16);
        sBits[i].in <== speed[i];
        cap[i] = LessEqThan(28);
        cap[i].in[0] <== speed[i] * 36;     // < 2^22
        cap[i].in[1] <== capScaled;
        cap[i].out === 1;
        acc[i + 1] <== acc[i] + speed[i];   // dt = 1 s: distance in cm
    }
    component under = LessThan(33);
    under.in[0] <== acc[N];
    under.in[1] <== maxDistanceCm;
    under.out === 1;

    // (1) commitment: minute leaves, then a full binary Poseidon tree (zero padding)
    component leaf[M];
    signal node[2 * W];                     // heap layout: node[1] is the root, leaves at node[W + k]
    for (var k = 0; k < M; k++) {
        leaf[k] = MinuteLeaf();
        leaf[k].minute <== windowStartMinute + k;
        leaf[k].salt <== salt[k];
        for (var j = 0; j < 60; j++) leaf[k].s[j] <== speed[60 * k + j];
        node[W + k] <== leaf[k].out;
    }
    for (var k = M; k < W; k++) node[W + k] <== 0;
    component h2[W];
    node[0] <== 0;
    for (var p = W - 1; p >= 1; p--) {
        h2[p] = Poseidon(2);
        h2[p].inputs[0] <== node[2 * p];
        h2[p].inputs[1] <== node[2 * p + 1];
        node[p] <== h2[p].out;
    }
    telemetryRoot === node[1];

    // bind the insurer's period id / challenge (a public input with a constraint on it)
    signal periodSquared;
    periodSquared <== periodId * periodId;
}

component main { public [telemetryRoot, windowStartMinute, maxDistanceCm, speedLimitKmh, periodId] } = UBIDistance(10, 4);   // 600 samples (10 minutes); bench sizes via build_ubi_distance.sh
