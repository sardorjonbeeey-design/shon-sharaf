#!/bin/bash
# downloads Poyo TTS outputs into voice/NN.mp3 + NN.json (char timestamps)
cd "$(dirname "$0")/voice"
n=0
while read id; do
  n=$((n+1)); f=$(printf "%02d" $n)
  ( for i in $(seq 1 120); do curl -sf -o "$f.mp3" "https://cdn.doculator.org/audios/$id/$id.mp3" && curl -sf -o "$f.json" "https://cdn.doculator.org/audios/$id/timestamps.json" && break; sleep 4; done ) &
done <<'L'
D27A3RC1ODW5WPA6
66IN313I8PCDP3Y1
3VFZW2QVBWROWDA7
0FDUKXC70JG5HASH
U00VA9NC94ECULS8
VO8N2XCGXBP2RJ82
RG160593Z4845AD3
EV7JCFNJ9IKT1KHC
VRJ6P3SWBRM9IR8Q
L7EJ5YQ8QTYQUXNH
QCL2U5YYR2IKUWJO
JCZDBIKLYDY4C2TW
W7K3KCE8LU38QS4M
6S8QDLYD9IEOP4G4
S9MH311XD19D9Z28
L337XL5J8TY9N7XS
L
wait; ls -la
