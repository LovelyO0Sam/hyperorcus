
void FUN_0e0c1dd8(int param_1,uint param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined1 auStack_28 [32];
  
  if (param_2 < 0x21) {
    if (param_1 != 0) {
      FUN_0e0c27fa(auStack_28,param_1,param_2);
      FUN_0e0bae50(auStack_28,param_2);
      return;
    }
    uVar1 = 4;
    uVar2 = 0;
  }
  else {
    uVar2 = 1;
    uVar1 = 1;
  }
  FUN_0e0c1dce(uVar1,0,uVar2);
  return;
}

