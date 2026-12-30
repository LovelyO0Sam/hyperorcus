using System;
using System.Collections.Generic;

namespace OrcusMonitor119 {
 internal sealed class FunctionalCheck {
  public const long DurationMs=15000;
  public bool Active{get;private set;}
  public bool Started{get;private set;}
  public long EndMs{get;private set;}
  private bool havePoint;
  private int px,py;
  public int Moves{get;private set;}
  public readonly int[] Down=new int[5],Up=new int[5],Pairs=new int[5],UnmatchedUp=new int[5];
  private readonly bool[] held=new bool[5];
  public static readonly string[] Names={"左键","右键","中键","侧键 X1","侧键 X2"};
  public void Begin(long now) {
   Started=true;Active=true;EndMs=checked(now+DurationMs);Moves=0;havePoint=false;
   Array.Clear(Down,0,5);Array.Clear(Up,0,5);Array.Clear(Pairs,0,5);
   Array.Clear(UnmatchedUp,0,5);Array.Clear(held,0,5);
  }
  public bool Tick(long now){if(Active&&now>=EndMs)Active=false;return Active;}
  public long Remaining(long now){return Active?Math.Max(0,EndMs-now):0;}
  public bool Move(long now,int x,int y) {
   if(!Tick(now))return false;
   bool changed=havePoint&&(x!=px||y!=py);if(changed)Moves++;
   havePoint=true;px=x;py=y;return true;
  }
  public void Button(long now,int index,bool down) {
   if(index<0||index>=5||!Tick(now))return;
   if(down) {Down[index]++;held[index]=true;}
   else {Up[index]++;if(held[index]){Pairs[index]++;held[index]=false;}else UnmatchedUp[index]++;}
  }
  public void Stop(){Active=false;}
  public bool Held(int index){return index>=0&&index<5&&held[index];}
 }
}
