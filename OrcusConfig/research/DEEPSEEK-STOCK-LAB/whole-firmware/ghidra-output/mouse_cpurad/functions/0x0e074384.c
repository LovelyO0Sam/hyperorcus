
undefined4 FUN_0e074384(undefined4 param_1,uint3 param_2,undefined4 param_3)

{
  int iVar1;
  undefined1 *puVar2;
  undefined4 uStack_14;
  undefined4 uStack_10;
  
  uStack_14 = (uint)param_2;
  uStack_10 = param_3;
  thunk_EXT_FUN_230007f4((int)&uStack_14 + 3);
  iVar1 = DAT_0e0743bc;
  *(undefined1 *)(DAT_0e0743bc + 0x44) = uStack_14._3_1_;
  *(undefined1 *)(iVar1 + 0x45) = 1;
  puVar2 = DAT_0e0743c0;
  *DAT_0e0743c0 = 1;
  FUN_0e0737f4(4,0,uStack_14._3_1_,puVar2,param_1);
  FUN_0e06c750(3);
  return 1;
}

