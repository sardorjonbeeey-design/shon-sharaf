# the recordings for shows.py (18 MB, not kept in git)
cd "$(dirname "$0")"; mkdir -p shows; B=https://huggingface.co/datasets/codepawl/cmu-mocap-glb/resolve/main
curl -sfL -o shows/05_11.glb $B/skeleton/05_11-dance-sideways-steps-pirouette/05_11-dance-sideways-steps-pirouette_skeleton.glb
curl -sfL -o shows/05_13.glb $B/skeleton/05_13-dance-small-jetes-pirouette/05_13-dance-small-jetes-pirouette_skeleton.glb
curl -sfL -o shows/120_02.glb $B/skeleton/120_02-gorilla/120_02-gorilla_skeleton.glb
curl -sfL -o shows/120_21.glb $B/skeleton/120_21-robot/120_21-robot_skeleton.glb
curl -sfL -o shows/12_04.glb $B/skeleton/12_04-tai-chi/12_04-tai-chi_skeleton.glb
curl -sfL -o shows/142_22.glb $B/skeleton/142_22-sneaky/142_22-sneaky_skeleton.glb
curl -sfL -o shows/14_01.glb $B/skeleton/14_01-boxing/14_01-boxing_skeleton.glb
curl -sfL -o shows/15_04.glb $B/skeleton/15_04-wash-windows-paint-hand-signals-dance-egyptian-w/15_04-wash-windows-paint-hand-signals-dance-egyptian-w_skeleton.glb
curl -sfL -o shows/55_01.glb $B/skeleton/55_01-dance-whirl/55_01-dance-whirl_skeleton.glb
curl -sfL -o shows/79_94.glb $B/skeleton/79_94-flexing/79_94-flexing_skeleton.glb
curl -sfL -o shows/83_61.glb $B/skeleton/83_61-hop-turn-360-degrees-left-in-air/83_61-hop-turn-360-degrees-left-in-air_skeleton.glb
curl -sfL -o shows/87_01.glb $B/skeleton/87_01-jump-with-kick-and-spin/87_01-jump-with-kick-and-spin_skeleton.glb
curl -sfL -o shows/88_01.glb $B/skeleton/88_01-backflip/88_01-backflip_skeleton.glb
curl -sfL -o shows/88_06.glb $B/skeleton/88_06-jump-and-spin-kick/88_06-jump-and-spin-kick_skeleton.glb
curl -sfL -o shows/90_05.glb $B/skeleton/90_05-jump-kick/90_05-jump-kick_skeleton.glb
curl -sfL -o shows/90_08.glb $B/skeleton/90_08-side-flip/90_08-side-flip_skeleton.glb
curl -sfL -o shows/90_30.glb $B/skeleton/90_30-russian-dance/90_30-russian-dance_skeleton.glb
curl -sfL -o shows/60_08.glb $B/skeleton/60_08-salsa-dance/60_08-salsa-dance_skeleton.glb
