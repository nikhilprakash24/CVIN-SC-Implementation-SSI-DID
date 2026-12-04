pragma circom 2.1.6;

/*
 * Toll passage (WP 2.1, idea P5): an unlinkable, prepaid toll for scenario X1.
 *
 * Statement. "I know an identity secret s and a credit-note secret n such that
 *   (1) Poseidon(s) is a leaf of the identity tree whose root is idRoot (the ministry's tree for one vehicle class);
 *   (2) Poseidon(n, 1) is a leaf of the credit tree whose root is noteRoot (the prepaid notes of one class and epoch);
 *   (3) nullifier     = Poseidon(s, corridorId, epoch)   (one passage per corridor and epoch);
 *   (4) noteNullifier = Poseidon(n, 2)                   (each prepaid note is spent once);
 * and the proof is bound to ticketHash (the external signal: gantry, corridor, epoch, class, trip salt)."
 *
 * Public outputs: nullifier, noteNullifier. Public inputs: idRoot, noteRoot, corridorId, epoch, ticketHash.
 * snarkjs order of public signals: [nullifier, noteNullifier, idRoot, noteRoot, corridorId, epoch, ticketHash].
 *
 * The class is not an input: the contract picks idRoot and noteRoot by the class the gantry claims, so a proof
 * against class EV's trees cannot settle as class CAR.
 *
 * Research artefact. The Groth16 keys come from a single-party local setup with fixed entropy (reproducible,
 * therefore INSECURE): anyone can forge proofs against these keys. A deployment needs a multi-party ceremony.
 */

include "../node_modules/circomlib/circuits/poseidon.circom";

// Poseidon Merkle inclusion; pathIndices[i] = 1 when the running node is the right child at level i.
// Same construction as zkvin.circom (redeclared because zkvin.circom has its own main component).
template MerkleInclusion(depth) {
    signal input leaf;
    signal input pathElements[depth];
    signal input pathIndices[depth];
    signal output root;

    signal cur[depth + 1];
    signal left[depth];
    signal right[depth];
    component h[depth];

    cur[0] <== leaf;
    for (var i = 0; i < depth; i++) {
        pathIndices[i] * (1 - pathIndices[i]) === 0;
        left[i] <== cur[i] + pathIndices[i] * (pathElements[i] - cur[i]);
        right[i] <== pathElements[i] + pathIndices[i] * (cur[i] - pathElements[i]);
        h[i] = Poseidon(2);
        h[i].inputs[0] <== left[i];
        h[i].inputs[1] <== right[i];
        cur[i + 1] <== h[i].out;
    }
    root <== cur[depth];
}

template TollPassage(idDepth, noteDepth) {
    // private
    signal input secret;
    signal input idPath[idDepth];
    signal input idIdx[idDepth];
    signal input noteSecret;
    signal input notePath[noteDepth];
    signal input noteIdx[noteDepth];
    // public
    signal input idRoot;
    signal input noteRoot;
    signal input corridorId;
    signal input epoch;
    signal input ticketHash;
    signal output nullifier;
    signal output noteNullifier;

    // (1) identity membership
    component idLeaf = Poseidon(1);
    idLeaf.inputs[0] <== secret;
    component idm = MerkleInclusion(idDepth);
    idm.leaf <== idLeaf.out;
    for (var i = 0; i < idDepth; i++) {
        idm.pathElements[i] <== idPath[i];
        idm.pathIndices[i] <== idIdx[i];
    }
    idRoot === idm.root;

    // (2) credit-note membership
    component noteLeaf = Poseidon(2);
    noteLeaf.inputs[0] <== noteSecret;
    noteLeaf.inputs[1] <== 1;
    component nm = MerkleInclusion(noteDepth);
    nm.leaf <== noteLeaf.out;
    for (var i = 0; i < noteDepth; i++) {
        nm.pathElements[i] <== notePath[i];
        nm.pathIndices[i] <== noteIdx[i];
    }
    noteRoot === nm.root;

    // (3) passage nullifier, scoped to corridor and epoch
    component nf = Poseidon(3);
    nf.inputs[0] <== secret;
    nf.inputs[1] <== corridorId;
    nf.inputs[2] <== epoch;
    nullifier <== nf.out;

    // (4) note nullifier
    component nnf = Poseidon(2);
    nnf.inputs[0] <== noteSecret;
    nnf.inputs[1] <== 2;
    noteNullifier <== nnf.out;

    // bind the external signal (a public input with a constraint on it)
    signal ticketSquared;
    ticketSquared <== ticketHash * ticketHash;
}

component main { public [idRoot, noteRoot, corridorId, epoch, ticketHash] } = TollPassage(16, 16);
