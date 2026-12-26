// How much a phone draws (audit C5, 2026-12-26). No pictures here, so check/ can test it.
// level 0 = best. A slow stretch lowers it, a long smooth stretch raises it again, at a break in play if there is one. A raise that fails makes the next try wait twice as long.
// Low Power Mode holds a phone at 30 pictures a second whatever is drawn: if drawing less does not help, the old quality comes back and 30 counts as smooth.
export class Quality{
  constructor(max){this.max=max;this.level=0;this.cap=false;this.wait=8;this.good=0;this.since=99;this.probe=null;this.rest=1;this.n=this.sum=0;this.fps=0}
  skip(s=1){this.rest=s;this.n=this.sum=0;if(this.probe){this.level=this.probe.from;this.probe=null}} // a new screen: the first moments do not count
  // real: seconds of this picture, brk: nobody plays right now. Returns true when the level changed
  tick(real,brk=false){if(this.rest>0){this.rest-=real;return false}this.sum+=Math.min(1,real);if(++this.n<45&&this.sum<1.6)return false;const f=this.sum/this.n,T=this.sum,L=this.level;this.n=this.sum=0;this.fps=1/f;this.since+=T;
    const slow=f>1/(this.cap?26:33);
    if(this.probe){if(--this.probe.n>0)return false;const P=this.probe;this.probe=null;if(f>P.f*.93){this.level=P.from;this.cap=true}return this.level!==L} // no gain: it was the 30 limit, not the drawing
    if(slow){this.good=0;if(this.level>=this.max)return false;if(this.since<12){this.wait=Math.min(120,this.wait*2)}const at30=!this.cap&&Math.abs(f-1/30)<.0016;if(at30)this.probe={f,from:L,n:2};this.level=Math.min(this.max,L+(at30||f>1/14?2:1));this.since=99;return true}
    if(this.level>0&&f<1/(this.cap?28.5:50)){this.good+=T;if(this.good>=this.wait&&(brk||this.good>=this.wait*2.5)){this.good=0;this.since=0;this.level--;return true}}else this.good=Math.max(0,this.good-T);return false}}
