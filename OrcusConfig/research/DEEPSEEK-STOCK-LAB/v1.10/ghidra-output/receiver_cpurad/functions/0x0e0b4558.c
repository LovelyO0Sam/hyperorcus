
undefined4 FUN_0e0b4558(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 local_1c;
  undefined4 uStack_18;
  int local_14;
  
  local_1c = DAT_0e0b45d0;
  uStack_18 = 0x200;
  local_14 = param_1;
  iVar1 = FUN_0e0ba198(DAT_0e0b45d8,&local_1c,DAT_0e0b45d4);
  if (iVar1 != DAT_0e0b45dc) {
    FUN_0e0bd45c(DAT_0e0b45e0,iVar1);
  }
  FUN_0e0b5750(0x28,0xfffffffc,0);
  uVar2 = DAT_0e0b45e8;
  *DAT_0e0b45e4 = param_1;
  FUN_0e0be5c6(0x2c,0xfffffffc,uVar2,param_1,0);
  FUN_0e0b570c(0x2c);
  iVar1 = FUN_0e0ba618(DAT_0e0b45ec);
  if (iVar1 == DAT_0e0b45dc) {
    uVar2 = 0;
    *DAT_0e0b45f4 = param_1 + 0xc;
  }
  else {
    FUN_0e0bd45c(DAT_0e0b45f0);
    uVar2 = 0xfffffff2;
  }
  return uVar2;
}

