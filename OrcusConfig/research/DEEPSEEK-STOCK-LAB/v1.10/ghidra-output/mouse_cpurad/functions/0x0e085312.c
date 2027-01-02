
void FUN_0e085312(int param_1,uint param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined1 auStack_28 [32];
  
  if (param_2 < 0x21) {
    if (param_1 != 0) {
      FUN_0e088668(auStack_28,param_1,param_2);
      FUN_0e07cd24(auStack_28,param_2);
      return;
    }
    uVar1 = 4;
    uVar2 = 0;
  }
  else {
    uVar2 = 1;
    uVar1 = 1;
  }
  FUN_0e085308(uVar1,0,uVar2);
  return;
}

