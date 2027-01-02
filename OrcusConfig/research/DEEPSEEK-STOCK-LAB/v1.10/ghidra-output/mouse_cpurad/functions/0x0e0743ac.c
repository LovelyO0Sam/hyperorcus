
undefined4 FUN_0e0743ac(undefined4 param_1,uint3 param_2,undefined4 param_3)

{
  int iVar1;
  undefined1 *puVar2;
  undefined4 uStack_14;
  undefined4 uStack_10;
  
  uStack_14 = (uint)param_2;
  uStack_10 = param_3;
  thunk_EXT_FUN_230007f4((int)&uStack_14 + 3);
  iVar1 = DAT_0e0743e4;
  *(undefined1 *)(DAT_0e0743e4 + 0x44) = uStack_14._3_1_;
  *(undefined1 *)(iVar1 + 0x45) = 1;
  puVar2 = DAT_0e0743e8;
  *DAT_0e0743e8 = 1;
  FUN_0e07381c(4,0,uStack_14._3_1_,puVar2,param_1);
  FUN_0e06c784(3);
  return 1;
}

